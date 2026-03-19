import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
import xgboost as xgb
from app.utils.logger import get_logger

logger = get_logger("vibration")

# ── Paths ──────────────────────────────────────────────────────
MODEL_DIR = Path(__file__).parent.parent.parent.parent.parent / "data" / "models"
DATA_PATH = Path(__file__).parent.parent.parent.parent.parent / "data" / "processed" / "vibration_training_data.csv"

# ── Constants ──────────────────────────────────────────────────
MATERIALS = {
    0: {"name": "Steel",     "E": 200e9, "rho": 7850, "nu": 0.30},
    1: {"name": "Aluminum",  "E": 70e9,  "rho": 2700, "nu": 0.33},
    2: {"name": "Titanium",  "E": 114e9, "rho": 4500, "nu": 0.34},
    3: {"name": "Composite", "E": 150e9, "rho": 1600, "nu": 0.30},
    4: {"name": "Cast Iron", "E": 170e9, "rho": 7200, "nu": 0.26},
}

BOUNDARY_CONDITIONS = {
    0: {"name": "Cantilever (Fixed-Free)",    "description": "One end fixed, one end free"},
    1: {"name": "Simply Supported",           "description": "Both ends pinned"},
    2: {"name": "Fixed-Fixed",                "description": "Both ends clamped"},
    3: {"name": "Free-Free",                  "description": "Both ends free (floating)"},
}

SHAPES = {
    0: {"name": "Beam",   "description": "Slender beam/rod structure"},
    1: {"name": "Plate",  "description": "Flat plate/panel"},
    2: {"name": "Shaft",  "description": "Rotating shaft"},
    3: {"name": "Frame",  "description": "Frame/structural member"},
    4: {"name": "Shell",  "description": "Thin shell/cylinder"},
}

MODE_SHAPES = {
    0: "1st Bending Mode (X-direction)",
    1: "2nd Bending Mode (X-direction)",
    2: "1st Torsional Mode",
    3: "1st Axial Mode",
}

FEATURE_COLS = [
    "length", "width", "height", "thickness", "mass",
    "material", "boundary_cond", "shape",
    "damping_ratio", "operating_rpm"
]

TARGET_COLS = [
    "fn1_hz", "fn2_hz", "fn3_hz", "fn4_hz",
    "fn1_damped_hz", "critical_rpm", "DAF"
]


def train_vibration_model() -> dict:
    """Train vibration analysis models."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Training data not found: {DATA_PATH}")

    df      = pd.read_csv(DATA_PATH)
    X       = df[FEATURE_COLS].values
    models  = {}
    metrics = {}

    for target in TARGET_COLS:
        y = np.log10(np.abs(df[target].values) + 1)

        X_tr, X_te, y_tr, y_te = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        model = xgb.XGBRegressor(
            n_estimators  = 300,
            max_depth     = 6,
            learning_rate = 0.1,
            subsample     = 0.8,
            random_state  = 42,
            verbosity     = 0
        )
        model.fit(X_tr, y_tr)

        r2 = r2_score(y_te, model.predict(X_te))
        models[target]  = model
        metrics[target] = {"r2_score": round(float(r2), 4)}
        logger.info(f"✅ {target}: R²={r2:.4f}")

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(models, MODEL_DIR / "vibration_models.pkl")
    logger.info("✅ Vibration models saved!")

    return {
        "status":       "trained",
        "samples_used": len(df),
        "metrics":      metrics
    }


def load_vibration_models():
    path = MODEL_DIR / "vibration_models.pkl"
    if not path.exists():
        raise FileNotFoundError(
            "Vibration model not trained. Call /vibration/train first."
        )
    return joblib.load(path)


def analyze_vibration(
    length:         float = 200.0,
    width:          float = 50.0,
    height:         float = 30.0,
    thickness:      float = 10.0,
    mass:           float = 2.0,
    material_id:    int   = 0,
    bc_id:          int   = 0,
    shape_id:       int   = 0,
    damping_ratio:  float = 0.05,
    operating_rpm:  float = 1500.0
) -> dict:
    """Perform vibration and modal analysis."""
    models  = load_vibration_models()
    mat     = MATERIALS[material_id]
    bc      = BOUNDARY_CONDITIONS[bc_id]
    shape   = SHAPES[shape_id]

    X = np.array([[
        length, width, height, thickness, mass,
        material_id, bc_id, shape_id,
        damping_ratio, operating_rpm
    ]])

    # Predictions
    def pred(target):
        val = float(models[target].predict(X)[0])
        return max(0.1, 10**val - 1)

    fn1         = pred("fn1_hz")
    fn2         = pred("fn2_hz")
    fn3         = pred("fn3_hz")
    fn4         = pred("fn4_hz")
    fn1_damped  = pred("fn1_damped_hz")
    crit_rpm    = pred("critical_rpm")
    DAF         = min(50, pred("DAF"))

    # Operating frequency
    op_freq     = operating_rpm / 60

    # Resonance check
    modes       = [fn1, fn2, fn3, fn4]
    resonance_risks = []
    for i, fn in enumerate(modes):
        ratio    = op_freq / fn
        if 0.8 <= ratio <= 1.2:
            risk = "🔴 CRITICAL RESONANCE"
        elif 0.7 <= ratio <= 1.3:
            risk = "🟠 HIGH RISK"
        elif 0.6 <= ratio <= 1.4:
            risk = "🟡 MEDIUM RISK"
        else:
            risk = "🟢 SAFE"

        resonance_risks.append({
            "mode":              i + 1,
            "mode_description":  MODE_SHAPES[i],
            "natural_freq_hz":   round(fn, 2),
            "natural_freq_rpm":  round(fn * 60, 1),
            "frequency_ratio":   round(ratio, 3),
            "risk_level":        risk
        })

    # Overall risk
    overall_risk = "🟢 SAFE"
    for r in resonance_risks:
        if "CRITICAL" in r["risk_level"]:
            overall_risk = "🔴 CRITICAL RESONANCE DETECTED"
            break
        elif "HIGH" in r["risk_level"]:
            overall_risk = "🟠 HIGH RESONANCE RISK"

    # Campbell diagram data
    campbell = generate_campbell_data(
        modes, operating_rpm
    )

    # Recommendations
    recommendations = generate_vibration_recommendations(
        resonance_risks, DAF, damping_ratio,
        fn1, operating_rpm
    )

    return {
        "input_parameters": {
            "dimensions_mm":    f"{length} × {width} × {height}",
            "mass_kg":          mass,
            "material":         mat["name"],
            "boundary_cond":    bc["name"],
            "shape_type":       shape["name"],
            "damping_ratio":    damping_ratio,
            "operating_rpm":    operating_rpm,
            "operating_freq_hz":round(op_freq, 2),
        },
        "modal_analysis": {
            "mode_1_hz":        round(fn1,        2),
            "mode_2_hz":        round(fn2,        2),
            "mode_3_hz":        round(fn3,        2),
            "mode_4_hz":        round(fn4,        2),
            "fn1_damped_hz":    round(fn1_damped, 2),
            "critical_speed_rpm":round(crit_rpm, 1),
            "damping_ratio":    damping_ratio,
        },
        "resonance_analysis": {
            "overall_risk":     overall_risk,
            "DAF":              round(DAF, 2),
            "modes":            resonance_risks,
        },
        "dynamic_response": {
            "dynamic_amplification_factor": round(DAF, 2),
            "static_deflection_multiplier": round(DAF, 2),
            "response_assessment": (
                "✅ Normal response"    if DAF < 2  else
                "⚠️ Elevated response"  if DAF < 5  else
                "🔴 Dangerous response — avoid this speed!"
            )
        },
        "campbell_diagram":   campbell,
        "recommendations":    recommendations,
        "material_properties": {
            "E_GPa":    mat["E"] / 1e9,
            "rho_kg_m3":mat["rho"],
            "nu":       mat["nu"]
        },
        "model": "XGBoost Modal Analyzer v1.0",
        "status": "success"
    }


def generate_campbell_data(
    modes: list,
    operating_rpm: float
) -> dict:
    """Generate Campbell diagram data."""
    rpm_range = np.linspace(0, operating_rpm * 2, 50)
    engine_orders = [1, 2, 3, 4, 6]

    excitation_lines = []
    for order in engine_orders:
        points = []
        for rpm in rpm_range:
            points.append({
                "rpm":  round(float(rpm), 1),
                "freq": round(float(rpm * order / 60), 2)
            })
        excitation_lines.append({
            "order":  order,
            "label":  f"{order}E",
            "points": points
        })

    natural_freq_lines = []
    for i, fn in enumerate(modes):
        natural_freq_lines.append({
            "mode":  i + 1,
            "fn_hz": round(fn, 2),
            "fn_rpm":round(fn * 60, 1)
        })

    # Find intersections
    crossings = []
    for order in engine_orders:
        for i, fn in enumerate(modes):
            crossing_rpm = fn * 60 / order
            if 0 < crossing_rpm < operating_rpm * 2:
                risk = "🔴 CRITICAL" if abs(
                    crossing_rpm - operating_rpm
                ) / operating_rpm < 0.1 else "⚠️ WARNING"
                crossings.append({
                    "engine_order":  order,
                    "mode":          i + 1,
                    "crossing_rpm":  round(crossing_rpm, 1),
                    "crossing_hz":   round(fn, 2),
                    "risk":          risk
                })

    return {
        "excitation_lines":    excitation_lines,
        "natural_freq_lines":  natural_freq_lines,
        "critical_crossings":  crossings,
        "operating_rpm":       operating_rpm
    }


def generate_vibration_recommendations(
    resonance_risks: list,
    DAF:             float,
    damping_ratio:   float,
    fn1:             float,
    operating_rpm:   float
) -> list:
    """Generate vibration control recommendations."""
    recs = []

    # Check for resonance
    for r in resonance_risks:
        if "CRITICAL" in r["risk_level"]:
            recs.append({
                "priority": "🔴 CRITICAL",
                "action":   f"Avoid operating at {operating_rpm:.0f} RPM",
                "detail":   f"Mode {r['mode']} natural frequency {r['natural_freq_hz']:.1f} Hz matches operating frequency. Change operating speed by ±20%."
            })

    # High DAF
    if DAF > 3:
        recs.append({
            "priority": "🔴 HIGH",
            "action":   "Add vibration damping",
            "detail":   f"DAF={DAF:.1f} indicates severe amplification. Add rubber mounts or viscoelastic dampers."
        })

    # Low damping
    if damping_ratio < 0.02:
        recs.append({
            "priority": "🟠 MEDIUM",
            "action":   "Increase structural damping",
            "detail":   f"Damping ratio {damping_ratio:.3f} is very low. Add damping treatment or use damped material."
        })

    # Frequency margin
    margin = abs(operating_rpm/60 - fn1) / fn1
    if margin < 0.3:
        recs.append({
            "priority": "🟠 MEDIUM",
            "action":   "Increase frequency separation margin",
            "detail":   f"Operating frequency is within 30% of Mode 1. Target >30% separation margin."
        })

    if not recs:
        recs.append({
            "priority": "🟢 GOOD",
            "action":   "Vibration design is acceptable",
            "detail":   "No resonance risk detected at operating speed. Standard inspection schedule is sufficient."
        })

    return recs
