import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
import xgboost as xgb
from app.utils.logger import get_logger

logger = get_logger("weld")

# ── Paths ──────────────────────────────────────────────────────
MODEL_DIR = Path(__file__).parent.parent.parent.parent.parent / "data" / "models"
DATA_PATH = Path(__file__).parent.parent.parent.parent.parent / "data" / "processed" / "weld_training_data.csv"

# ── Constants ──────────────────────────────────────────────────
JOINT_TYPES = {
    0: {"name": "Butt Joint",    "efficiency": 0.90, "best_for": "Full penetration, high strength"},
    1: {"name": "Fillet Joint",  "efficiency": 0.75, "best_for": "Corner connections, T-joints"},
    2: {"name": "Lap Joint",     "efficiency": 0.65, "best_for": "Sheet metal, overlapping plates"},
    3: {"name": "T-Joint",       "efficiency": 0.80, "best_for": "Structural frames, brackets"},
    4: {"name": "Corner Joint",  "efficiency": 0.70, "best_for": "Box sections, enclosures"},
}

MATERIALS = {
    0: {"name": "Mild Steel",       "Sut": 420, "preheat_req": False},
    1: {"name": "Stainless Steel",  "Sut": 520, "preheat_req": False},
    2: {"name": "Aluminum",         "Sut": 200, "preheat_req": False},
    3: {"name": "High Strength Steel","Sut": 700, "preheat_req": True},
}

ELECTRODES = {
    0: {"name": "E6013", "strength": 420, "application": "General purpose mild steel"},
    1: {"name": "E7018", "strength": 490, "application": "Low hydrogen, structural"},
    2: {"name": "E308",  "strength": 520, "application": "Stainless steel"},
    3: {"name": "ER4043","strength": 280, "application": "Aluminum MIG/TIG"},
}

LOADING_TYPES = {
    0: {"name": "Tension",  "factor": 1.000},
    1: {"name": "Shear",    "factor": 0.577},
    2: {"name": "Bending",  "factor": 0.750},
    3: {"name": "Combined", "factor": 0.650},
}

WELD_QUALITY = {
    0: {"name": "Poor",      "factor": 0.70, "description": "Visible defects"},
    1: {"name": "Average",   "factor": 0.85, "description": "Minor porosity"},
    2: {"name": "Good",      "factor": 0.95, "description": "Few minor defects"},
    3: {"name": "Excellent", "factor": 1.00, "description": "No defects, NDT passed"},
}

FEATURE_COLS = [
    "joint_type", "throat_thick", "weld_length",
    "base_material", "electrode", "loading_type",
    "applied_force", "preheat_temp", "weld_passes", "weld_quality"
]

TARGET_COLS = [
    "weld_strength", "allowable_load", "safety_factor",
    "weld_stress", "haz_width", "failure_prob_pct"
]


def train_weld_model() -> dict:
    """Train weld joint analysis models."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Training data not found: {DATA_PATH}")

    df      = pd.read_csv(DATA_PATH)
    X       = df[FEATURE_COLS].values
    models  = {}
    metrics = {}

    for target in TARGET_COLS:
        y = df[target].values
        X_tr, X_te, y_tr, y_te = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        model = xgb.XGBRegressor(
            n_estimators=300, max_depth=6,
            learning_rate=0.1, random_state=42, verbosity=0
        )
        model.fit(X_tr, y_tr)
        r2 = r2_score(y_te, model.predict(X_te))
        models[target]  = model
        metrics[target] = {"r2_score": round(float(r2), 4)}
        logger.info(f"✅ {target}: R²={r2:.4f}")

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(models, MODEL_DIR / "weld_models.pkl")
    logger.info("✅ Weld models saved!")

    return {
        "status":       "trained",
        "samples_used": len(df),
        "metrics":      metrics
    }


def load_weld_models():
    path = MODEL_DIR / "weld_models.pkl"
    if not path.exists():
        raise FileNotFoundError(
            "Weld model not trained. Call /weld/train first."
        )
    return joblib.load(path)


def analyze_weld(
    joint_type:    int   = 1,
    throat_thick:  float = 8.0,
    weld_length:   float = 100.0,
    material_id:   int   = 0,
    electrode_id:  int   = 0,
    loading_type:  int   = 0,
    applied_force: float = 50000.0,
    preheat_temp:  float = 0.0,
    weld_passes:   int   = 1,
    weld_quality:  int   = 2
) -> dict:
    """Analyze weld joint strength and safety."""
    models = load_weld_models()

    joint   = JOINT_TYPES[joint_type]
    mat     = MATERIALS[material_id]
    elec    = ELECTRODES[electrode_id]
    load    = LOADING_TYPES[loading_type]
    qual    = WELD_QUALITY[weld_quality]

    X = np.array([[
        joint_type, throat_thick, weld_length,
        material_id, electrode_id, loading_type,
        applied_force, preheat_temp, weld_passes, weld_quality
    ]])

    # Predictions
    weld_strength  = max(100, float(models["weld_strength"].predict(X)[0]))
    allowable_load = max(100, float(models["allowable_load"].predict(X)[0]))
    safety_factor  = max(0.1, float(models["safety_factor"].predict(X)[0]))
    weld_stress    = max(0,   float(models["weld_stress"].predict(X)[0]))
    haz_width      = max(1,   float(models["haz_width"].predict(X)[0]))
    fail_prob      = np.clip(float(models["failure_prob_pct"].predict(X)[0]), 0, 100)

    # Weld area
    weld_area = throat_thick * weld_length

    # Risk assessment
    if safety_factor >= 2.5:
        risk_level  = "🟢 SAFE"
        assessment  = "✅ Weld joint is well within safe limits"
    elif safety_factor >= 1.5:
        risk_level  = "🟡 ACCEPTABLE"
        assessment  = "⚠️ Weld is acceptable but improvement recommended"
    elif safety_factor >= 1.0:
        risk_level  = "🟠 MARGINAL"
        assessment  = "⚠️ Weld is marginal — increase weld size or reduce load"
    else:
        risk_level  = "🔴 UNSAFE"
        assessment  = "❌ Weld will fail — immediate redesign required"

    # Failure modes
    failure_modes = predict_failure_modes(
        weld_stress, mat["Sut"], elec["strength"],
        joint_type, weld_quality, preheat_temp
    )

    # NDT recommendation
    ndt = recommend_ndt(weld_quality, safety_factor, mat)

    # Post weld treatment
    pwht = recommend_pwht(
        mat, throat_thick, weld_passes, preheat_temp
    )

    # Recommendations
    recommendations = generate_weld_recommendations(
        safety_factor, weld_quality, joint_type,
        throat_thick, preheat_temp, material_id
    )

    return {
        "input_parameters": {
            "joint_type":      joint["name"],
            "throat_thickness":f"{throat_thick} mm",
            "weld_length":     f"{weld_length} mm",
            "weld_area_mm2":   round(weld_area, 1),
            "material":        mat["name"],
            "electrode":       elec["name"],
            "loading_type":    load["name"],
            "applied_force_N": applied_force,
            "preheat_temp_C":  preheat_temp,
            "weld_passes":     weld_passes,
            "weld_quality":    qual["name"],
        },
        "weld_analysis": {
            "weld_strength_N":  round(weld_strength,  0),
            "allowable_load_N": round(allowable_load,  0),
            "applied_load_N":   applied_force,
            "weld_stress_MPa":  round(weld_stress,    2),
            "safety_factor":    round(safety_factor,  3),
            "joint_efficiency": f"{joint['efficiency']*100:.0f}%",
            "risk_level":       risk_level,
            "assessment":       assessment,
        },
        "haz_analysis": {
            "haz_width_mm":     round(haz_width, 2),
            "haz_risk":         "⚠️ Wide HAZ" if haz_width > 10 else "✅ Normal HAZ",
            "preheat_required": mat["preheat_req"],
            "preheat_temp_C":   preheat_temp,
        },
        "failure_modes":      failure_modes,
        "failure_probability":round(fail_prob, 1),
        "ndt_recommendation": ndt,
        "pwht_recommendation":pwht,
        "recommendations":    recommendations,
        "standards":          ["AWS D1.1", "IS 816", "BS EN 1011"],
        "model": "XGBoost Weld Analyzer v1.0",
        "status": "success"
    }


def predict_failure_modes(
    stress: float, Sut: float, Se: float,
    joint_type: int, quality: int, preheat: float
) -> list:
    """Predict likely failure modes."""
    modes = []
    ratio = stress / (Se + 1e-6)

    if ratio > 0.8:
        modes.append({
            "mode":        "Weld Metal Fracture",
            "probability": "High",
            "location":    "Weld throat",
            "prevention":  "Use higher strength electrode"
        })

    if joint_type in [1, 3] and quality <= 1:
        modes.append({
            "mode":        "Toe Cracking",
            "probability": "Medium",
            "location":    "Weld toe (HAZ boundary)",
            "prevention":  "Improve weld profile, reduce stress concentration"
        })

    if preheat < 50 and Sut > 550:
        modes.append({
            "mode":        "Hydrogen Cracking",
            "probability": "Medium",
            "location":    "HAZ",
            "prevention":  "Apply preheat 100-150°C, use low hydrogen electrode"
        })

    if not modes:
        modes.append({
            "mode":        "No Critical Failure Mode",
            "probability": "Low",
            "location":    "N/A",
            "prevention":  "Maintain current welding procedure"
        })

    return modes


def recommend_ndt(quality: int, sf: float, mat: dict) -> dict:
    """Recommend Non-Destructive Testing."""
    if sf < 1.5 or quality <= 1:
        return {
            "required":   True,
            "methods":    ["Ultrasonic Testing (UT)", "Radiographic Testing (RT)"],
            "frequency":  "100% inspection",
            "standard":   "AWS D1.1 Level B"
        }
    elif sf < 2.0:
        return {
            "required":   True,
            "methods":    ["Magnetic Particle Testing (MT)", "Visual Inspection (VT)"],
            "frequency":  "10% random sampling",
            "standard":   "AWS D1.1 Level C"
        }
    else:
        return {
            "required":   False,
            "methods":    ["Visual Inspection (VT)"],
            "frequency":  "Spot check",
            "standard":   "AWS D1.1 Level D"
        }


def recommend_pwht(
    mat: dict, throat: float,
    passes: int, preheat: float
) -> dict:
    """Recommend Post Weld Heat Treatment."""
    required = (
        mat["preheat_req"] or
        throat > 20 or
        passes > 3
    )
    return {
        "required":    required,
        "temperature": "600-650°C" if required else "Not required",
        "duration":    f"{max(1, int(throat/25))} hour(s)" if required else "N/A",
        "benefit":     "Stress relief, improve toughness" if required else "N/A",
        "cooling":     "Slow furnace cool to 300°C" if required else "N/A"
    }


def generate_weld_recommendations(
    sf: float, quality: int, joint_type: int,
    throat: float, preheat: float, material_id: int
) -> list:
    """Generate weld improvement recommendations."""
    recs = []

    if sf < 1.5:
        recs.append({
            "priority": "🔴 CRITICAL",
            "action":   "Increase weld size immediately",
            "detail":   f"Safety factor {sf:.2f} is below 1.5. Increase throat thickness by {max(2, int((1.5/sf - 1) * throat))} mm."
        })

    if quality <= 1:
        recs.append({
            "priority": "🟠 HIGH",
            "action":   "Improve welding technique",
            "detail":   "Poor weld quality reduces strength by 30%. Use qualified welder and proper procedure."
        })

    if joint_type == 2:
        recs.append({
            "priority": "🟡 MEDIUM",
            "action":   "Consider joint redesign",
            "detail":   "Lap joints have lowest efficiency (65%). Consider butt or T-joint for better strength."
        })

    if material_id == 3 and preheat < 100:
        recs.append({
            "priority": "🟠 HIGH",
            "action":   "Apply preheat treatment",
            "detail":   "High strength steel requires preheat of 100-150°C to prevent hydrogen cracking."
        })

    if not recs:
        recs.append({
            "priority": "🟢 GOOD",
            "action":   "Weld design is acceptable",
            "detail":   "Current weld parameters meet requirements. Maintain welding procedure specification (WPS)."
        })

    return recs