import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, r2_score
from sklearn.preprocessing import LabelEncoder
import xgboost as xgb

# ── Paths ─────────────────────────────────────────────────────
MODEL_DIR   = Path(__file__).parent.parent.parent.parent.parent / "data" / "models"
DATA_PATH   = Path(__file__).parent.parent.parent.parent.parent / "data" / "processed" / "fmea_training_data.csv"

FEATURE_COLS = [
    "max_stress", "safety_factor", "deformation",
    "is_hollow", "hole_count", "thin_walls",
    "sharp_edges", "temperature", "surface_area",
    "mass", "shape_complexity"
]

FAILURE_NAMES = {
    0: "Fatigue Crack",
    1: "Yielding / Plastic Deformation",
    2: "Buckling / Instability",
    3: "Corrosion / Oxidation",
    4: "Fracture / Sudden Failure"
}

FAILURE_CAUSES = {
    0: "Cyclic loading on sharp edges or stress concentrations",
    1: "Applied stress exceeds material yield strength",
    2: "Compressive load on thin-walled or hollow sections",
    3: "High temperature exposure or chemical environment",
    4: "Extreme overload or brittle material behavior"
}

FAILURE_EFFECTS = {
    0: "Gradual crack propagation leading to component failure",
    1: "Permanent deformation, loss of dimensional accuracy",
    2: "Sudden collapse under compressive loading",
    3: "Material degradation, reduced load capacity over time",
    4: "Catastrophic sudden failure, safety hazard"
}

RECOMMENDATIONS = {
    0: [
        "Add fillets (R ≥ 2mm) at all stress concentration points",
        "Apply surface treatments (shot peening, nitriding)",
        "Reduce cyclic load amplitude or add vibration damping",
        "Increase cross-section at high-stress regions"
    ],
    1: [
        "Increase cross-sectional area to reduce stress",
        "Use higher yield strength material",
        "Redistribute load with design changes",
        "Add reinforcement ribs or gussets"
    ],
    2: [
        "Increase wall thickness minimum 2mm",
        "Add internal stiffeners or ribs",
        "Reduce unsupported length",
        "Use closed section profiles (box, tube)"
    ],
    3: [
        "Apply protective coating (zinc, epoxy, anodizing)",
        "Use corrosion-resistant material (316 SS, titanium)",
        "Reduce operating temperature if possible",
        "Add drainage holes to prevent moisture accumulation"
    ],
    4: [
        "Perform detailed FEA analysis immediately",
        "Reduce applied load or add safety factor ≥ 3",
        "Use tougher material grade (higher KIC)",
        "Add crack arrest features (holes at crack tips)"
    ]
}


def train_fmea_models() -> dict:
    """Train FMEA classification and regression models."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Training data not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)
    X  = df[FEATURE_COLS].values

    # ── Train failure mode classifier ─────────────────────────
    y_mode = df["failure_mode"].values
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y_mode, test_size=0.2, random_state=42
    )

    clf = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.1,
        random_state=42,
        verbosity=0
    )
    clf.fit(X_tr, y_tr)
    acc = accuracy_score(y_te, clf.predict(X_te))
    print(f"✅ Failure mode classifier accuracy: {acc:.4f}")

    # ── Train RPN regressors ──────────────────────────────────
    rpn_models  = {}
    rpn_metrics = {}

    for target in ["severity", "occurrence", "detection", "rpn"]:
        y_t = df[target].values
        X_tr2, X_te2, y_tr2, y_te2 = train_test_split(
            X, y_t, test_size=0.2, random_state=42
        )
        reg = xgb.XGBRegressor(
            n_estimators=150,
            max_depth=4,
            learning_rate=0.1,
            random_state=42,
            verbosity=0
        )
        reg.fit(X_tr2, y_tr2)
        r2  = r2_score(y_te2, reg.predict(X_te2))
        rpn_models[target]  = reg
        rpn_metrics[target] = round(float(r2), 4)
        print(f"✅ {target} regressor R²: {r2:.4f}")

    # ── Save models ───────────────────────────────────────────
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(clf,        MODEL_DIR / "fmea_classifier.pkl")
    joblib.dump(rpn_models, MODEL_DIR / "fmea_rpn_models.pkl")
    print("✅ FMEA models saved!")

    return {
        "status":             "trained",
        "samples_used":       len(df),
        "classifier_accuracy": round(acc, 4),
        "rpn_r2_scores":      rpn_metrics
    }


def load_fmea_models():
    """Load trained FMEA models."""
    clf_path = MODEL_DIR / "fmea_classifier.pkl"
    rpn_path = MODEL_DIR / "fmea_rpn_models.pkl"

    if not clf_path.exists():
        raise FileNotFoundError("FMEA models not trained. Call /fmea/train first.")

    clf        = joblib.load(clf_path)
    rpn_models = joblib.load(rpn_path)
    return clf, rpn_models


def run_fmea_analysis(features: dict) -> dict:
    """Run full FMEA analysis on component features."""
    clf, rpn_models = load_fmea_models()

    # ── Build feature vector ──────────────────────────────────
    X = np.array([[
        features.get("max_stress",       100.0),
        features.get("safety_factor",      2.0),
        features.get("deformation",        1.0),
        features.get("is_hollow",          0),
        features.get("hole_count",         0),
        features.get("thin_walls",         0),
        features.get("sharp_edges",        0),
        features.get("temperature",       25.0),
        features.get("surface_area",    5000.0),
        features.get("mass",               1.0),
        features.get("shape_complexity",   1),
    ]])

    # ── Predict failure modes ─────────────────────────────────
    mode_probs  = clf.predict_proba(X)[0]
    top3_modes  = np.argsort(mode_probs)[::-1][:3]

    # ── Predict RPN components ────────────────────────────────
    severity   = int(np.clip(round(rpn_models["severity"].predict(X)[0]),   1, 10))
    occurrence = int(np.clip(round(rpn_models["occurrence"].predict(X)[0]), 1, 10))
    detection  = int(np.clip(round(rpn_models["detection"].predict(X)[0]),  1, 10))
    rpn        = severity * occurrence * detection

    # ── Build FMEA table ──────────────────────────────────────
    fmea_table = []
    for mode_id in top3_modes:
        prob     = float(mode_probs[mode_id])
        if prob < 0.05:
            continue

        s = severity
        o = max(1, int(occurrence * prob * 2))
        d = detection
        r = s * o * d

        fmea_table.append({
            "failure_mode":     FAILURE_NAMES[mode_id],
            "cause":            FAILURE_CAUSES[mode_id],
            "effect":           FAILURE_EFFECTS[mode_id],
            "severity":         s,
            "occurrence":       min(10, o),
            "detection":        d,
            "rpn":              r,
            "probability_pct":  round(prob * 100, 1),
            "risk_level":       get_risk_level(r),
            "recommendations":  RECOMMENDATIONS[mode_id]
        })

    # Sort by RPN
    fmea_table.sort(key=lambda x: x["rpn"], reverse=True)

    # ── Overall Risk Assessment ───────────────────────────────
    max_rpn      = max([f["rpn"] for f in fmea_table], default=0)
    overall_risk = get_risk_level(max_rpn)

    # ── Critical actions ──────────────────────────────────────
    critical = [
        f for f in fmea_table
        if f["rpn"] > 200 or f["severity"] >= 8
    ]

    return {
        "component_features": features,
        "fmea_table":         fmea_table,
        "summary": {
            "total_failure_modes":  len(fmea_table),
            "highest_rpn":          max_rpn,
            "overall_risk":         overall_risk,
            "critical_items":       len(critical),
            "severity":             severity,
            "occurrence":           occurrence,
            "detection":            detection
        },
        "critical_actions":   critical[:2] if critical else [],
        "overall_assessment": generate_assessment(
            overall_risk, fmea_table, features
        ),
        "status":             "success"
    }


def get_risk_level(rpn: int) -> str:
    if rpn >= 200:  return "🔴 CRITICAL"
    if rpn >= 120:  return "🟠 HIGH"
    if rpn >= 60:   return "🟡 MEDIUM"
    return "🟢 LOW"


def generate_assessment(
    risk: str,
    fmea_table: list,
    features: dict
) -> str:
    sf    = features.get("safety_factor", 2.0)
    stress= features.get("max_stress",  100.0)

    if "CRITICAL" in risk:
        return (
            f"⚠️ CRITICAL RISK: Component requires immediate redesign. "
            f"Safety factor {sf:.1f} is insufficient for stress of "
            f"{stress:.0f} MPa. Address all RPN > 200 items before manufacturing."
        )
    elif "HIGH" in risk:
        return (
            f"⚠️ HIGH RISK: Component needs design improvements. "
            f"Review recommendations for top failure modes before proceeding."
        )
    elif "MEDIUM" in risk:
        return (
            f"✅ MEDIUM RISK: Component is acceptable with minor improvements. "
            f"Implement low-cost recommendations to reduce risk."
        )
    else:
        return (
            f"✅ LOW RISK: Component design is acceptable. "
            f"Standard quality control procedures are sufficient."
        )