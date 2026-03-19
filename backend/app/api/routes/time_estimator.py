from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import Optional
from slowapi import Limiter
from slowapi.util import get_remote_address

router  = APIRouter()
limiter = Limiter(key_func=get_remote_address)


class TimeInput(BaseModel):
    volume:          Optional[float] = 150000
    surface_area:    Optional[float] = 34000
    length:          Optional[float] = 100
    width:           Optional[float] = 50
    height:          Optional[float] = 30
    complexity:      Optional[int]   = 1
    hole_count:      Optional[int]   = 2
    thread_count:    Optional[int]   = 0
    surface_count:   Optional[int]   = 4
    tolerance_grade: Optional[int]   = 1
    quantity:        Optional[int]   = 1
    machine_id:      Optional[int]   = 1
    material_id:     Optional[int]   = 0
    shifts_per_day:  Optional[int]   = 1
    hours_per_shift: Optional[float] = 8.0
    start_date:      Optional[str]   = None


@router.post("/train")
async def train_time():
    """Train manufacturing time estimation model."""
    try:
        from app.services.time_estimator.engine import train_time_model
        result = train_time_model()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/estimate")
@limiter.limit("20/minute")
async def estimate_time(request: Request, data: TimeInput):
    """Estimate manufacturing time for a component."""
    try:
        from app.services.time_estimator.engine import estimate_time
        result = estimate_time(
            volume          = data.volume,
            surface_area    = data.surface_area,
            length          = data.length,
            width           = data.width,
            height          = data.height,
            complexity      = data.complexity,
            hole_count      = data.hole_count,
            thread_count    = data.thread_count,
            surface_count   = data.surface_count,
            tolerance_grade = data.tolerance_grade,
            quantity        = data.quantity,
            machine_id      = data.machine_id,
            material_id     = data.material_id,
            shifts_per_day  = data.shifts_per_day,
            hours_per_shift = data.hours_per_shift,
            start_date      = data.start_date
        )
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/machines")
async def list_machines():
    return {
        "machines": [
            {"id": 0, "name": "CNC Lathe",       "rate": "₹800/hr",  "best_for": "Shafts, rods"     },
            {"id": 1, "name": "CNC Mill 3-Axis",  "rate": "₹1000/hr", "best_for": "Blocks, plates"   },
            {"id": 2, "name": "CNC Mill 5-Axis",  "rate": "₹1800/hr", "best_for": "Complex 3D parts" },
            {"id": 3, "name": "CNC Grinder",      "rate": "₹1500/hr", "best_for": "High precision"    },
            {"id": 4, "name": "EDM",              "rate": "₹2500/hr", "best_for": "Hard materials"    },
        ]
    }


@router.get("/info")
async def time_info():
    return {
        "module":      "Manufacturing Time Estimator",
        "method":      "XGBoost ML + MTM (Methods-Time Measurement)",
        "description": "Predicts machining time, delivery date and cost",
        "outputs": {
            "setup_time":       "Machine preparation time (hrs)",
            "roughing_time":    "Bulk material removal (hrs)",
            "finishing_time":   "Final dimension machining (hrs)",
            "drilling_time":    "Holes and threading (hrs)",
            "inspection_time":  "Quality control (hrs)",
            "total_batch_hrs":  "Total time for all parts (hrs)",
            "delivery_date":    "Expected completion date",
            "quantity_analysis":"Cost/time at different quantities"
        }
    }