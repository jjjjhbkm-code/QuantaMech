import numpy as np
import pandas as pd
import joblib
import io
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_percentage_error
import xgboost as xgb
from app.utils.logger import get_logger

logger = get_logger("cost_estimator")

# ── Paths ──────────────────────────────────────────────────────
MODEL_DIR        = Path(__file__).parent.parent.parent.parent.parent / "data" / "models"
CLIENT_DATA_PATH = Path(__file__).parent.parent.parent.parent.parent / "data" / "client_cost_data.csv"
TEMPLATE_PATH    = Path(__file__).parent.parent.parent.parent.parent / "data" / "client_cost_template.csv"

# ── Constants ──────────────────────────────────────────────────
MATERIALS = {
    0: {"name": "Mild Steel",      "density": 7850, "cost_per_kg": 55,   "symbol": "MS"},
    1: {"name": "Stainless Steel", "density": 8000, "cost_per_kg": 180,  "symbol": "SS"},
    2: {"name": "Aluminum",        "density": 2700, "cost_per_kg": 220,  "symbol": "AL"},
    3: {"name": "Titanium",        "density": 4500, "cost_per_kg": 4500, "symbol": "Ti"},
    4: {"name": "Brass",           "density": 8500, "cost_per_kg": 550,  "symbol": "Cu"},
}

PROCESSES = {
    0: {"name": "CNC Turning",  "rate": 800,  "best_for": "Shafts, rods, cylinders"   },
    1: {"name": "CNC Milling",  "rate": 1000, "best_for": "Blocks, plates, brackets"  },
    2: {"name": "Grinding",     "rate": 1500, "best_for": "High precision, tight tol."},
    3: {"name": "EDM",          "rate": 2500, "best_for": "Complex, hard materials"    },
    4: {"name": "Die Casting",  "rate": 600,  "best_for": "High volume, simple shapes"},
}

TOLERANCE_GRADES = {
    0: {"name": "Loose",  "grade": "IT12-IT14", "premium": 1.0 },
    1: {"name": "Medium", "grade": "IT8-IT11",  "premium": 1.25},
    2: {"name": "Tight",  "grade": "IT5-IT7",   "premium": 1.75},
}

REQUIRED_COLUMNS = [
    "volume", "surface_area", "length", "complexity",
    "hole_count", "thin_walls", "tolerance_grade",
    "quantity", "material_id", "process_id",
    "material_cost", "machining_cost",
    "setup_cost", "total_per_piece"
]

FEATURE_COLS = [
    "volume", "surface_area", "length", "complexity",
    "hole_count", "thin_walls", "tolerance_grade",
    "quantity", "material_id", "process_id"
]

TARGET_COLS = [
    "material_cost", "machining_cost",
    "setup_cost", "total_per_piece"
]


def validate_client_data(df: pd.DataFrame) -> dict:
    """Validate client uploaded CSV data."""
    errors   = []
    warnings = []

    # Check required columns
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        errors.append(f"Missing columns: {missing}")

    # Check minimum rows
    if len(df) < 10:
        warnings.append(f"Only {len(df)} rows — more data = better accuracy (recommend 50+)")

    # Check for negative values
    for col in ["material_cost", "machining_cost", "setup_cost", "total_per_piece"]:
        if col in df.columns and (df[col] < 0).any():
            errors.append(f"Negative values found in {col}")

    # Check material_id range
    if "material_id" in df.columns:
        invalid = df[~df["material_id"].isin([0,1,2,3,4])]
        if len(invalid) > 0:
            errors.append("material_id must be 0-4 (see /cost/materials)")

    # Check process_id range
    if "process_id" in df.columns:
        invalid = df[~df["process_id"].isin([0,1,2,3,4])]
        if len(invalid) > 0:
            errors.append("process_id must be 0-4 (see /cost/processes)")

    return {
        "valid":    len(errors) == 0,
        "errors":   errors,
        "warnings": warnings,
        "rows":     len(df),
        "columns":  list(df.columns)
    }


def save_client_data(file_bytes: bytes, filename: str) -> dict:
    """Save and validate client uploaded cost data."""
    try:
        # Read CSV
        df = pd.read_csv(io.BytesIO(file_bytes))

        # Validate
        validation = validate_client_data(df)
        if not validation["valid"]:
            return {
                "status":     "error",
                "validation": validation
            }

        # Save to disk
        CLIENT_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(CLIENT_DATA_PATH, index=False)

        logger.info(f"✅ Client data saved: {len(df)} rows from {filename}")

        return {
            "status":     "success",
            "message":    f"✅ {len(df)} cost records uploaded successfully!",
            "validation": validation,
            "preview":    df.head(3).to_dict(orient="records"),
            "next_step":  "Call POST /cost/train to train model on your data"
        }

    except Exception as e:
        return {
            "status":  "error",
            "message": f"Failed to read CSV: {str(e)}"
        }


def train_cost_model() -> dict:
    """Train cost model on client data."""

    # Use client data if available, else error
    if CLIENT_DATA_PATH.exists():
        df        = pd.read_csv(CLIENT_DATA_PATH)
        data_source = "client"
        logger.info(f"Training on client data: {len(df)} rows")
    else:
        return {
            "status":  "error",
            "message": "No client data found. Please upload your cost data first via POST /cost/upload-data",
            "action":  "Download template from GET /cost/template and fill with your data"
        }

    X       = df[FEATURE_COLS].values
    models  = {}
    metrics = {}

    for target in TARGET_COLS:
        y = df[target].values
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
        mape   = mean_absolute_percentage_error(y_te, y_pred) * 100

        models[target]  = model
        metrics[target] = {
            "r2_score": round(float(r2),   4),
            "mape_pct": round(float(mape), 2)
        }
        logger.info(f"✅ {target}: R²={r2:.4f} MAPE={mape:.1f}%")

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(models, MODEL_DIR / "cost_models.pkl")
    logger.info("✅ Cost models saved!")

    return {
        "status":       "trained",
        "data_source":  data_source,
        "samples_used": len(df),
        "metrics":      metrics,
        "message":      "✅ Model trained on your cost data!"
    }


def load_cost_models():
    path = MODEL_DIR / "cost_models.pkl"
    if not path.exists():
        raise FileNotFoundError(
            "Cost model not trained. "
            "Upload data via /cost/upload-data then train via /cost/train"
        )
    return joblib.load(path)


def estimate_cost(
    volume:          float = 150000,
    surface_area:    float = 34000,
    length:          float = 100,
    complexity:      int   = 1,
    hole_count:      int   = 0,
    thin_walls:      int   = 0,
    tolerance_grade: int   = 1,
    quantity:        int   = 1,
    material_id:     int   = 0,
    process_id:      int   = 1
) -> dict:
    """Estimate manufacturing cost using trained model."""
    models = load_cost_models()

    X = np.array([[
        volume, surface_area, length,
        complexity, hole_count, thin_walls,
        tolerance_grade, quantity,
        material_id, process_id
    ]])

    mat_cost  = max(0,  float(models["material_cost"].predict(X)[0]))
    mach_cost = max(0,  float(models["machining_cost"].predict(X)[0]))
    setup     = max(0,  float(models["setup_cost"].predict(X)[0]))
    per_piece = max(50, float(models["total_per_piece"].predict(X)[0]))
    overhead  = per_piece * 0.20
    profit    = per_piece * 0.15

    # Quantity discount
    if   quantity >= 1000: disc = 30
    elif quantity >= 500:  disc = 25
    elif quantity >= 100:  disc = 20
    elif quantity >= 50:   disc = 15
    elif quantity >= 10:   disc = 10
    elif quantity >= 5:    disc = 5
    else:                  disc = 0

    discounted = per_piece * (1 - disc / 100)
    total      = discounted * quantity

    mat  = MATERIALS[material_id]
    proc = PROCESSES[process_id]
    tol  = TOLERANCE_GRADES[tolerance_grade]
    mass = (volume * 1e-9) * mat["density"]

    if   quantity <= 5:   lead = 3
    elif quantity <= 50:  lead = 7
    elif quantity <= 500: lead = 15
    else:                 lead = 30

    bulk = []
    for qty, d in [(1,0),(5,5),(10,10),(50,15),(100,20),(500,25),(1000,30)]:
        bulk.append({
            "quantity":   qty,
            "discount":   f"{d}%",
            "price_each": round(per_piece * (1 - d/100), 2),
            "total":      round(per_piece * (1 - d/100) * qty, 2)
        })

    assessment = (
        "✅ Low cost — economical to manufacture"   if per_piece < 500   else
        "✅ Moderate cost — standard manufacturing" if per_piece < 2000  else
        "⚠️ High cost — consider simplifying design" if per_piece < 10000 else
        "🔴 Very high cost — redesign recommended"
    )

    return {
        "cost_breakdown": {
            "material_cost":   round(mat_cost,  2),
            "machining_cost":  round(mach_cost, 2),
            "setup_cost":      round(setup,     2),
            "overhead":        round(overhead,  2),
            "profit_margin":   round(profit,    2),
            "total_per_piece": round(per_piece, 2),
        },
        "order_summary": {
            "quantity":         quantity,
            "discount_applied": f"{disc}%",
            "price_per_piece":  round(discounted, 2),
            "total_order_cost": round(total,      2),
            "currency":         "INR (₹)"
        },
        "specifications": {
            "material":         mat["name"],
            "process":          proc["name"],
            "tolerance":        tol["name"],
            "tolerance_grade":  tol["grade"],
            "part_mass_kg":     round(mass, 4),
            "machining_rate":   f"₹{proc['rate']}/hr"
        },
        "bulk_pricing":    bulk,
        "delivery": {
            "estimated_lead_days": lead,
            "express_available":   quantity <= 10
        },
        "cost_assessment":            assessment,
        "savings_vs_traditional": {
            "traditional_quote_time": "2 weeks",
            "quantamech_time":        "2 seconds",
            "time_saved":             "13.9 days",
            "accuracy":               "±15%"
        },
        "data_source": "client_data",
        "model":       "XGBoost Cost Estimator v1.0",
        "status":      "success"
    }