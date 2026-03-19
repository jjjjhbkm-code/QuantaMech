from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import Optional
from slowapi import Limiter
from slowapi.util import get_remote_address

router  = APIRouter()
limiter = Limiter(key_func=get_remote_address)


class FatigueInput(BaseModel):
    stress_max:     Optional[float] = 200.0
    stress_min:     Optional[float] = 0.0
    material_id:    Optional[int]   = 0
    surface_id:     Optional[int]   = 2
    size_id:        Optional[int]   = 1
    temperature:    Optional[float] = 25.0
    kt:             Optional[float] = 1.5
    reliability_id: Optional[int]   = 1
    operating_rpm:  Optional[float] = 1000.0


@router.post("/train")
async def train_fatigue():
    """Train fatigue life prediction model."""
    try:
        from app.services.fatigue.engine import train_fatigue_model
        result = train_fatigue_model()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/predict")
@limiter.limit("20/minute")
async def predict_fatigue(request: Request, data: FatigueInput):
    """Predict fatigue life of a component."""
    try:
        from app.services.fatigue.engine import predict_fatigue_life
        result = predict_fatigue_life(
            stress_max     = data.stress_max,
            stress_min     = data.stress_min,
            material_id    = data.material_id,
            surface_id     = data.surface_id,
            size_id        = data.size_id,
            temperature    = data.temperature,
            kt             = data.kt,
            reliability_id = data.reliability_id,
            operating_rpm  = data.operating_rpm
        )
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/materials")
async def fatigue_materials():
    return {
        "materials": [
            {"id": 0, "name": "Mild Steel",  "Sut": "420 MPa", "Se_ratio": "50% of Sut"},
            {"id": 1, "name": "Alloy Steel", "Sut": "800 MPa", "Se_ratio": "50% of Sut"},
            {"id": 2, "name": "Aluminum",    "Sut": "300 MPa", "Se_ratio": "40% of Sut"},
            {"id": 3, "name": "Titanium",    "Sut": "950 MPa", "Se_ratio": "45% of Sut"},
            {"id": 4, "name": "Cast Iron",   "Sut": "250 MPa", "Se_ratio": "35% of Sut"},
        ]
    }


@router.get("/surface-finishes")
async def surface_finishes():
    return {
        "surfaces": [
            {"id": 0, "name": "Mirror Polished", "factor": 1.00, "Ra": "< 0.1 μm" },
            {"id": 1, "name": "Ground",          "factor": 0.90, "Ra": "0.1-0.8 μm"},
            {"id": 2, "name": "Machined",        "factor": 0.80, "Ra": "0.8-3.2 μm"},
            {"id": 3, "name": "As-Forged",       "factor": 0.65, "Ra": "3.2-12 μm" },
            {"id": 4, "name": "Corroded",        "factor": 0.45, "Ra": "> 12 μm"   },
        ]
    }


@router.get("/info")
async def fatigue_info():
    return {
        "module":      "Fatigue Life Prediction",
        "method":      "Modified Goodman + Marin Equation + XGBoost ML",
        "standards":   ["ASME", "DIN 743", "ISO 6336"],
        "description": "Predicts cycles to failure under cyclic loading",
        "inputs": {
            "stress_max":     "Maximum stress in cycle (MPa)",
            "stress_min":     "Minimum stress in cycle (MPa, negative=compression)",
            "material_id":    "Material type (0-4)",
            "surface_id":     "Surface finish quality (0-4)",
            "size_id":        "Part size category (0-2)",
            "temperature":    "Operating temperature (°C)",
            "kt":             "Stress concentration factor (1.0-4.0)",
            "reliability_id": "Required reliability level (0-3)",
            "operating_rpm":  "Operating speed (RPM)"
        },
        "outputs": {
            "cycles_to_failure":  "Predicted fatigue life in cycles",
            "safe_cycles":        "Conservative safe life (cycles)",
            "failure_probability":"Probability of failure (%)",
            "endurance_limit":    "Modified endurance limit (MPa)",
            "time_analysis":      "Life in hours/days/years",
            "recommendations":    "Design improvement suggestions"
        }
    }