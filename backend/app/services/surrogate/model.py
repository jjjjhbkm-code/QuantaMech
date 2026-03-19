import numpy as np
import pandas as pd
import joblib
import os
from pathlib import Path
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
import xgboost as xgb

# Paths
MODEL_DIR  = Path(__file__).parent.parent.parent.parent.parent / "data" / "models"
MODEL_PATH = MODEL_DIR / "surrogate_model.pkl"
SCALER_PATH= MODEL_DIR / "surrogate_scaler.pkl"
DATA_PATH  = Path(__file__).parent.parent.parent.parent.parent / "data" / "processed" / "surrogate_training_data.csv"

FEATURE_COLS = [
    "length", "width", "height", "volume",
    "surface_area", "mass", "applied_load",
    "temperature", "is_hollow", "hole_count"
]

TARGET_COLS = [
    "max_stress", "deformation",
    "safety_factor", "nat_frequency"
]


def train_surrogate_model() -> dict:
    """Train XGBoost surrogate model on simulation data."""

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Training data not found at {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)
    X  = df[FEATURE_COLS].values
    y  = df[TARGET_COLS].values

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Scale features
    scaler  = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test  = scaler.transform(X_test)

    # Train XGBoost for each target
    models  = {}
    metrics = {}

    for i, target in enumerate(TARGET_COLS):
        model = xgb.XGBRegressor(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            random_state=42,
            verbosity=0
        )
        model.fit(X_train, y_train[:, i])

        y_pred = model.predict(X_test)
        r2     = r2_score(y_test[:, i], y_pred)
        mae    = mean_absolute_error(y_test[:, i], y_pred)

        models[target]  = model
        metrics[target] = {
            "r2_score": round(float(r2), 4),
            "mae":      round(float(mae), 4)
        }

        print(f"✅ {target}: R²={r2:.4f}, MAE={mae:.4f}")

    # Save models and scaler
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(models,  MODEL_PATH)
    joblib.dump(scaler,  SCALER_PATH)
    print(f"✅ Models saved to {MODEL_DIR}")

    return {
        "status":       "trained",
        "samples_used": len(df),
        "features":     FEATURE_COLS,
        "targets":      TARGET_COLS,
        "metrics":      metrics
    }


def load_surrogate_model():
    """Load trained model from disk."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Model not trained yet. Call /surrogate/train first.")
    models = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    return models, scaler


def predict_surrogate(geometry_params: dict) -> dict:
    """Run prediction using trained surrogate model."""
    models, scaler = load_surrogate_model()

    # Build feature vector
    features = np.array([[
        geometry_params.get("length",       100.0),
        geometry_params.get("width",         50.0),
        geometry_params.get("height",        30.0),
        geometry_params.get("volume",    150000.0),
        geometry_params.get("surface_area", 34000.0),
        geometry_params.get("mass",           1.18),
        geometry_params.get("applied_load", 1000.0),
        geometry_params.get("temperature",    25.0),
        geometry_params.get("is_hollow",       0.0),
        geometry_params.get("hole_count",      0.0),
    ]])

    features_scaled = scaler.transform(features)

    predictions = {}
    for target, model in models.items():
        val = float(model.predict(features_scaled)[0])
        predictions[target] = round(val, 4)

    # Add interpretations
    sf = predictions.get("safety_factor", 1.0)
    predictions["safety_assessment"] = (
        "✅ Safe"     if sf >= 2.0 else
        "⚠️ Marginal" if sf >= 1.2 else
        "❌ Unsafe"
    )

    stress = predictions.get("max_stress", 0)
    predictions["stress_assessment"] = (
        "✅ Well below yield" if stress < 125 else
        "⚠️ Approaching yield" if stress < 200 else
        "❌ Exceeds yield strength"
    )

    return {
        "input_parameters": geometry_params,
        "predictions":      predictions,
        "units": {
            "max_stress":   "MPa",
            "deformation":  "mm",
            "safety_factor":"dimensionless",
            "nat_frequency":"Hz"
        },
        "model": "XGBoost Surrogate v1.0",
        "status": "success"
    }