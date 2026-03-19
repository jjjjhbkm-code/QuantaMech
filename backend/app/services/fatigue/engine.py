import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
import xgboost as xgb
from app.utils.logger import get_logger

logger = get_logger("fatigue")

# ── Paths ──────────────────────────────────────────────────────
MODEL_DIR = Path(__file__).parent.parent.parent.parent.parent / "data" / "models"
DATA_PATH = Path(__file__).parent.parent.parent.parent.parent / "data" / "processed" / "fatigue_training_data.csv"

# ── Constants ──────────────────────────────────────────────────
MATERIALS = {
    0: {"name": "Mild Steel",   "Sut": 420,  "Se_ratio": 0.50, "color": "#4a9eff"},
    1: {"name": "Alloy Steel",  "Sut": 800,  "Se_ratio": 0.50, "color": "#ff6b35"},
    2: {"name": "Aluminum",     "Sut": 300,  "Se_ratio": 0.40, "color": "#00ff88"},
    3: {"name": "Titanium",     "Sut": 950,  "Se_ratio": 0.45, "color": "#ffd700"},
    4: {"name": "Cast Iron",    "Sut": 250,  "Se_ratio": 0.35, "color": "#aa88ff"},
}

SURFACES = {
    0: {"name": "Mirror Polished", "factor": 1.00},
    1: {"name": "Ground",          "factor": 0.90},
    2: {"name": "Machined",        "factor": 0.80},
    3: {"name": "As-Forged",       "factor": 0.65},
    4: {"name": "Corroded",        "factor": 0.45},
}

SIZES = {
    0: {"name": "Small (< 10mm)",   "factor": 1.00},
    1: {"name": "Medium (10-50mm)", "factor": 0.85},
    2: {"name": "Large (> 50mm)",   "factor": 0.70},
}

RELIABILITIES = {
    0: {"name": "50%",   "factor": 1.000},
    1: {"name": "90%",   "factor": 0.897},
    2: {"name": "99%",   "factor": 0.814},
    3: {"name": "99.9%", "factor": 0.753},
}

FEATURE_COLS = [
    "stress_max", "stress_min", "stress_mean",
    "stress_amplitude", "stress_ratio",
    "material", "surface", "size_category",
    "temperature", "kt", "reliability",
    "Sut", "Se"
]

TARGET_COLS = ["N_failure", "N_safe", "failure_prob_pct"]


def train_fatigue_model() -> dict:
    """Train fatigue life prediction models."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Training data not found: {DATA_PATH}")

    df      = pd.read_csv(DATA_PATH)
    X       = df[FEATURE_COLS].values
    models  = {}
    metrics = {}

    for target in TARGET_COLS:
        y = np.log10(df[target].values + 1)  # log scale for cycles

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

        y_pred = model.predict(X_te)
        r2     = r2_score(y_te, y_pred)

        models[target]  = model
        metrics[target] = {"r2_score": round(float(r2), 4)}
        logger.info(f"✅ {target}: R²={r2:.4f}")

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(models, MODEL_DIR / "fatigue_models.pkl")
    logger.info("✅ Fatigue models saved!")

    return {
        "status":       "trained",
        "samples_used": len(df),
        "metrics":      metrics
    }


def load_fatigue_models():
    path = MODEL_DIR / "fatigue_models.pkl"
    if not path.exists():
        raise FileNotFoundError(
            "Fatigue model not trained. Call /fatigue/train first."
        )
    return joblib.load(path)


def calculate_endurance_limit(
    material_id: int,
    surface_id:  int,
    size_id:     int,
    reliability_id: int,
    kt:          float,
    temperature: float
) -> dict:
    """Calculate modified endurance limit using Marin equation."""
    mat = MATERIALS[material_id]
    Sut = mat["Sut"]
    Se_base = Sut * mat["Se_ratio"]

    # Correction factors
    ka = SURFACES[surface_id]["factor"]
    kb = SIZES[size_id]["factor"]
    kd = (1.0 if temperature <= 70 else
          max(0.72, 1.0 - 0.001 * (temperature - 70)))
    ke = RELIABILITIES[reliability_id]["factor"]
    q  = 0.9
    kf = 1 + q * (kt - 1)

    Se = (ka * kb * kd * ke / kf) * Se_base
    Se = max(10, Se)

    return {
        "Se_modified":          round(Se,      2),
        "Se_base":              round(Se_base, 2),
        "surface_factor_ka":    round(ka, 3),
        "size_factor_kb":       round(kb, 3),
        "temp_factor_kd":       round(kd, 3),
        "reliability_factor_ke":round(ke, 3),
        "stress_conc_kf":       round(kf, 3),
    }


def predict_fatigue_life(
    stress_max:     float = 200.0,
    stress_min:     float = 0.0,
    material_id:    int   = 0,
    surface_id:     int   = 2,
    size_id:        int   = 1,
    temperature:    float = 25.0,
    kt:             float = 1.5,
    reliability_id: int   = 1,
    operating_rpm:  float = 1000.0
) -> dict:
    """Predict fatigue life of a component."""
    models = load_fatigue_models()

    # Derived values
    stress_mean = (stress_max + stress_min) / 2
    stress_amp  = (stress_max - stress_min) / 2
    stress_ratio= stress_min / max(stress_max, 0.001)
    mat         = MATERIALS[material_id]
    Sut         = mat["Sut"]

    # Endurance limit
    endurance   = calculate_endurance_limit(
        material_id, surface_id, size_id,
        reliability_id, kt, temperature
    )
    Se = endurance["Se_modified"]

    # Feature vector
    X = np.array([[
        stress_max, stress_min, stress_mean,
        stress_amp, stress_ratio,
        material_id, surface_id, size_id,
        temperature, kt, reliability_id,
        Sut, Se
    ]])

    # Predictions (in log10 scale)
    N_f_log    = float(models["N_failure"].predict(X)[0])
    N_safe_log = float(models["N_safe"].predict(X)[0])
    fail_prob  = float(models["failure_prob_pct"].predict(X)[0])

    N_failure  = max(1000, 10**N_f_log - 1)
    N_safe     = max(1000, 10**N_safe_log - 1)
    fail_prob  = np.clip(fail_prob, 0, 100)

    # Time calculations
    cycles_per_hour  = operating_rpm * 60
    hours_to_failure = N_failure / max(cycles_per_hour, 1)
    hours_safe       = N_safe    / max(cycles_per_hour, 1)
    days_to_failure  = hours_to_failure / 24
    days_safe        = hours_safe / 24

    # Life assessment
    if N_failure >= 1e8:
        life_status = "✅ INFINITE LIFE — Below endurance limit"
        risk_level  = "🟢 SAFE"
    elif N_failure >= 1e6:
        life_status = "✅ LONG LIFE — Acceptable for most applications"
        risk_level  = "🟡 LOW RISK"
    elif N_failure >= 1e5:
        life_status = "⚠️ LIMITED LIFE — Maintenance schedule required"
        risk_level  = "🟠 MEDIUM RISK"
    else:
        life_status = "🔴 SHORT LIFE — Immediate redesign required"
        risk_level  = "🔴 HIGH RISK"

    # Recommendations
    recommendations = generate_recommendations(
        stress_max, Se, Sut, surface_id,
        kt, N_failure, material_id
    )

    # Miners rule damage per year
    cycles_per_year  = operating_rpm * 60 * 24 * 365
    damage_per_year  = cycles_per_year / max(N_failure, 1)

    return {
        "input_parameters": {
            "max_stress_MPa":   stress_max,
            "min_stress_MPa":   stress_min,
            "mean_stress_MPa":  round(stress_mean, 2),
            "amplitude_MPa":    round(stress_amp,  2),
            "stress_ratio_R":   round(stress_ratio,3),
            "material":         mat["name"],
            "surface_finish":   SURFACES[surface_id]["name"],
            "part_size":        SIZES[size_id]["name"],
            "temperature_C":    temperature,
            "kt_factor":        kt,
            "reliability":      RELIABILITIES[reliability_id]["name"],
            "operating_rpm":    operating_rpm,
        },
        "endurance_limit":  endurance,
        "fatigue_life": {
            "cycles_to_failure":  round(N_failure),
            "safe_cycles":        round(N_safe),
            "failure_probability":round(fail_prob, 1),
            "life_status":        life_status,
            "risk_level":         risk_level,
        },
        "time_analysis": {
            "hours_to_failure":  round(hours_to_failure, 1),
            "days_to_failure":   round(days_to_failure,  1),
            "hours_safe_life":   round(hours_safe,       1),
            "days_safe_life":    round(days_safe,        1),
            "operating_rpm":     operating_rpm,
            "damage_per_year":   round(damage_per_year,  4),
            "estimated_years":   round(1/max(damage_per_year, 0.0001), 1),
        },
        "material_properties": {
            "name":              mat["name"],
            "Sut_MPa":           Sut,
            "Se_modified_MPa":   round(Se, 2),
            "safety_margin":     round((Se - stress_amp) / max(stress_amp, 1) * 100, 1),
        },
        "goodman_diagram": generate_goodman_data(
            Sut, Se, stress_mean, stress_amp
        ),
        "recommendations":  recommendations,
        "model": "XGBoost Fatigue Predictor v1.0",
        "status": "success"
    }


def generate_goodman_data(
    Sut: float, Se: float,
    actual_mean: float, actual_amp: float
) -> dict:
    """Generate Modified Goodman diagram data points."""
    points = []
    for sm in np.linspace(0, Sut, 20):
        sa = Se * (1 - sm/Sut)
        points.append({
            "mean_stress":      round(float(sm), 2),
            "allowable_amplitude": round(float(sa), 2)
        })

    return {
        "goodman_line":    points,
        "actual_point": {
            "mean_stress":  round(actual_mean, 2),
            "amplitude":    round(actual_amp,  2)
        },
        "is_safe": bool(
            actual_amp <= Se * (1 - actual_mean/max(Sut, 1))
        )
    }


def generate_recommendations(
    stress_max: float, Se: float, Sut: float,
    surface_id: int, kt: float,
    N_failure: float, material_id: int
) -> list:
    """Generate actionable recommendations."""
    recs = []

    if stress_max > Se:
        recs.append({
            "priority": "🔴 HIGH",
            "action":   "Reduce operating stress below endurance limit",
            "detail":   f"Current max stress ({stress_max:.0f} MPa) exceeds endurance limit ({Se:.0f} MPa). Reduce load or increase cross-section."
        })

    if surface_id >= 3:
        recs.append({
            "priority": "🟠 MEDIUM",
            "action":   "Improve surface finish",
            "detail":   "Poor surface finish reduces fatigue life by up to 55%. Use grinding or polishing."
        })

    if kt > 2.0:
        recs.append({
            "priority": "🟠 MEDIUM",
            "action":   f"Reduce stress concentration (Kt={kt:.1f})",
            "detail":   "Add fillets R ≥ 2mm at stress risers. Target Kt < 1.5."
        })

    if N_failure < 1e6:
        recs.append({
            "priority": "🔴 HIGH",
            "action":   "Apply shot peening",
            "detail":   "Shot peening introduces compressive residual stress, increasing fatigue life by 20-50%."
        })

    if material_id == 4:
        recs.append({
            "priority": "🟡 LOW",
            "action":   "Consider material upgrade",
            "detail":   "Cast iron has no true endurance limit. Consider steel for cyclic loading."
        })

    if not recs:
        recs.append({
            "priority": "🟢 GOOD",
            "action":   "Design is acceptable",
            "detail":   "Fatigue life meets requirements. Maintain current design and inspection schedule."
        })

    return recs