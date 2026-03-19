import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from datetime import datetime, timedelta
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_percentage_error
import xgboost as xgb
from app.utils.logger import get_logger

logger = get_logger("time_estimator")

# ── Paths ──────────────────────────────────────────────────────
MODEL_DIR = Path(__file__).parent.parent.parent.parent.parent / "data" / "models"
DATA_PATH = Path(__file__).parent.parent.parent.parent.parent / "data" / "processed" / "time_training_data.csv"

# ── Constants ──────────────────────────────────────────────────
MACHINES = {
    0: {"name": "CNC Lathe",        "rate": 800,  "best_for": "Shafts, rods, cylinders"    },
    1: {"name": "CNC Mill 3-Axis",  "rate": 1000, "best_for": "Blocks, plates, brackets"   },
    2: {"name": "CNC Mill 5-Axis",  "rate": 1800, "best_for": "Complex 3D geometry"         },
    3: {"name": "CNC Grinder",      "rate": 1500, "best_for": "High precision, hardened parts"},
    4: {"name": "EDM",              "rate": 2500, "best_for": "Hard materials, complex shapes"},
}

MATERIALS = {
    0: {"name": "Mild Steel",      "hardness": 150, "machinability": 0.75},
    1: {"name": "Stainless Steel", "hardness": 200, "machinability": 0.50},
    2: {"name": "Aluminum",        "hardness": 80,  "machinability": 1.00},
    3: {"name": "Titanium",        "hardness": 300, "machinability": 0.35},
    4: {"name": "Cast Iron",       "hardness": 200, "machinability": 0.60},
}

TOLERANCES = {
    0: {"name": "Loose (IT12-14)",  "inspection_multiplier": 1.0},
    1: {"name": "Medium (IT8-11)",  "inspection_multiplier": 1.5},
    2: {"name": "Tight (IT5-7)",    "inspection_multiplier": 2.5},
}

FEATURE_COLS = [
    "volume", "surface_area", "length", "width", "height",
    "complexity", "hole_count", "thread_count", "surface_count",
    "tolerance_grade", "quantity", "machine", "hardness", "material"
]

TARGET_COLS = [
    "setup_time", "roughing_time", "finishing_time",
    "drilling_time", "inspection_time", "total_per_piece"
]


def train_time_model() -> dict:
    """Train manufacturing time estimation models."""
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
    joblib.dump(models, MODEL_DIR / "time_models.pkl")
    logger.info("✅ Time estimation models saved!")

    return {
        "status":       "trained",
        "samples_used": len(df),
        "metrics":      metrics
    }


def load_time_models():
    path = MODEL_DIR / "time_models.pkl"
    if not path.exists():
        raise FileNotFoundError(
            "Time model not trained. Call /time/train first."
        )
    return joblib.load(path)


def estimate_time(
    volume:          float = 150000,
    surface_area:    float = 34000,
    length:          float = 100,
    width:           float = 50,
    height:          float = 30,
    complexity:      int   = 1,
    hole_count:      int   = 2,
    thread_count:    int   = 0,
    surface_count:   int   = 4,
    tolerance_grade: int   = 1,
    quantity:        int   = 1,
    machine_id:      int   = 1,
    material_id:     int   = 0,
    shifts_per_day:  int   = 1,
    hours_per_shift: float = 8.0,
    start_date:      str   = None
) -> dict:
    """Estimate manufacturing time for a component."""
    models  = load_time_models()
    mat     = MATERIALS[material_id]
    machine = MACHINES[machine_id]

    X = np.array([[
        volume, surface_area, length, width, height,
        complexity, hole_count, thread_count, surface_count,
        tolerance_grade, quantity,
        machine_id, mat["hardness"], material_id
    ]])

    # Predictions
    setup_t    = max(0.1, float(models["setup_time"].predict(X)[0]))
    roughing_t = max(0.1, float(models["roughing_time"].predict(X)[0]))
    finishing_t= max(0.1, float(models["finishing_time"].predict(X)[0]))
    drilling_t = max(0.0, float(models["drilling_time"].predict(X)[0]))
    inspect_t  = max(0.1, float(models["inspection_time"].predict(X)[0]))
    per_piece  = max(0.2, float(models["total_per_piece"].predict(X)[0]))

    # Total batch time
    total_batch = (
        setup_t +
        (roughing_t + finishing_t + drilling_t + inspect_t) * quantity
    )

    # Machine cost
    machine_cost_total = total_batch * machine["rate"]
    machine_cost_piece = per_piece   * machine["rate"]

    # Working hours per day
    work_hours_day = shifts_per_day * hours_per_shift

    # Days needed
    days_needed    = total_batch / max(work_hours_day, 1)
    days_needed    = max(1, int(np.ceil(days_needed)))

    # Delivery date
    if start_date:
        try:
            start  = datetime.strptime(start_date, "%Y-%m-%d")
        except:
            start  = datetime.now()
    else:
        start      = datetime.now()

    # Add working days (skip weekends)
    delivery = start
    days_added = 0
    while days_added < days_needed:
        delivery  += timedelta(days=1)
        if delivery.weekday() < 5:  # Mon-Fri
            days_added += 1

    # Efficiency recommendations
    recommendations = generate_time_recommendations(
        complexity, hole_count, thread_count,
        tolerance_grade, machine_id, per_piece
    )

    # Operations breakdown
    operations = [
        {
            "operation":    "Machine Setup",
            "time_hours":   round(setup_t,     2),
            "time_minutes": round(setup_t*60,  0),
            "cost":         round(setup_t * machine["rate"], 2),
            "per_batch":    True
        },
        {
            "operation":    "Roughing",
            "time_hours":   round(roughing_t,     2),
            "time_minutes": round(roughing_t*60,  0),
            "cost_per_pc":  round(roughing_t * machine["rate"], 2),
            "per_batch":    False
        },
        {
            "operation":    "Finishing",
            "time_hours":   round(finishing_t,     2),
            "time_minutes": round(finishing_t*60,  0),
            "cost_per_pc":  round(finishing_t * machine["rate"], 2),
            "per_batch":    False
        },
        {
            "operation":    "Drilling/Threading",
            "time_hours":   round(drilling_t,     2),
            "time_minutes": round(drilling_t*60,  0),
            "cost_per_pc":  round(drilling_t * machine["rate"], 2),
            "per_batch":    False
        },
        {
            "operation":    "Inspection/QC",
            "time_hours":   round(inspect_t,     2),
            "time_minutes": round(inspect_t*60,  0),
            "cost_per_pc":  round(inspect_t * machine["rate"], 2),
            "per_batch":    False
        },
    ]

    # Quantity scaling analysis
    qty_analysis = []
    for qty in [1, 5, 10, 50, 100, 500]:
        batch_t = setup_t + (roughing_t+finishing_t+drilling_t+inspect_t)*qty
        qty_analysis.append({
            "quantity":          qty,
            "total_hours":       round(batch_t, 2),
            "hours_per_piece":   round(batch_t/qty, 2),
            "cost_total":        round(batch_t * machine["rate"], 2),
            "cost_per_piece":    round(batch_t/qty * machine["rate"], 2),
            "days_needed":       max(1, int(np.ceil(batch_t/work_hours_day)))
        })

    return {
        "input_parameters": {
            "component_volume_mm3":  volume,
            "quantity":              quantity,
            "machine":               machine["name"],
            "material":              mat["name"],
            "complexity":            complexity,
            "holes":                 hole_count,
            "threads":               thread_count,
            "tolerance":             TOLERANCES[tolerance_grade]["name"],
            "shifts_per_day":        shifts_per_day,
            "hours_per_shift":       hours_per_shift,
        },
        "time_breakdown": {
            "setup_time_hrs":        round(setup_t,     2),
            "roughing_time_hrs":     round(roughing_t,  2),
            "finishing_time_hrs":    round(finishing_t, 2),
            "drilling_time_hrs":     round(drilling_t,  2),
            "inspection_time_hrs":   round(inspect_t,   2),
            "total_per_piece_hrs":   round(per_piece,   2),
            "total_batch_hrs":       round(total_batch, 2),
            "total_per_piece_mins":  round(per_piece*60,1),
        },
        "cost_summary": {
            "machine_rate_per_hr":   machine["rate"],
            "machining_cost_per_pc": round(machine_cost_piece, 2),
            "total_machining_cost":  round(machine_cost_total, 2),
            "currency":              "INR (₹)"
        },
        "schedule": {
            "working_hours_per_day": work_hours_day,
            "production_days":       days_needed,
            "start_date":            start.strftime("%Y-%m-%d"),
            "delivery_date":         delivery.strftime("%Y-%m-%d"),
            "delivery_day":          delivery.strftime("%A"),
        },
        "operations":         operations,
        "quantity_analysis":  qty_analysis,
        "recommendations":    recommendations,
        "model": "XGBoost Time Estimator v1.0",
        "status": "success"
    }


def generate_time_recommendations(
    complexity:      int,
    hole_count:      int,
    thread_count:    int,
    tolerance_grade: int,
    machine_id:      int,
    per_piece:       float
) -> list:
    """Generate time reduction recommendations."""
    recs = []

    if complexity >= 3:
        recs.append({
            "priority": "🔴 HIGH",
            "action":   "Simplify geometry",
            "saving":   "20-35% time reduction",
            "detail":   "Complex geometry significantly increases machining time. Consider design simplification."
        })

    if hole_count > 8:
        recs.append({
            "priority": "🟠 MEDIUM",
            "action":   "Use gang drilling",
            "saving":   "15-25% drilling time reduction",
            "detail":   f"{hole_count} holes detected. Use multi-spindle or gang drilling fixture."
        })

    if tolerance_grade >= 2:
        recs.append({
            "priority": "🟠 MEDIUM",
            "action":   "Review tight tolerances",
            "saving":   "30-40% inspection time reduction",
            "detail":   "Tight tolerances increase inspection time. Only specify tight tolerances where functionally required."
        })

    if machine_id == 4:
        recs.append({
            "priority": "🟡 LOW",
            "action":   "Consider conventional machining",
            "saving":   "40-60% cost reduction",
            "detail":   "EDM is expensive. If material allows, switch to CNC milling."
        })

    if per_piece > 10:
        recs.append({
            "priority": "🟠 MEDIUM",
            "action":   "Increase batch size",
            "saving":   "Setup cost spread over more parts",
            "detail":   f"Current cycle time {per_piece:.1f} hrs/pc. Larger batches reduce effective setup time per piece."
        })

    if not recs:
        recs.append({
            "priority": "🟢 GOOD",
            "action":   "Time estimate is optimal",
            "saving":   "N/A",
            "detail":   "Manufacturing time is within acceptable range for this part complexity."
        })

    return recs