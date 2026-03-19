from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import Optional
from slowapi import Limiter
from slowapi.util import get_remote_address

router  = APIRouter()
limiter = Limiter(key_func=get_remote_address)


class VibrationInput(BaseModel):
    length:        Optional[float] = 200.0
    width:         Optional[float] = 50.0
    height:        Optional[float] = 30.0
    thickness:     Optional[float] = 10.0
    mass:          Optional[float] = 2.0
    material_id:   Optional[int]   = 0
    bc_id:         Optional[int]   = 0
    shape_id:      Optional[int]   = 0
    damping_ratio: Optional[float] = 0.05
    operating_rpm: Optional[float] = 1500.0


@router.post("/train")
async def train_vibration():
    """Train vibration analysis model."""
    try:
        from app.services.vibration.engine import train_vibration_model
        result = train_vibration_model()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze")
@limiter.limit("20/minute")
async def analyze_vibration(request: Request, data: VibrationInput):
    """Perform vibration and modal analysis."""
    try:
        from app.services.vibration.engine import analyze_vibration
        result = analyze_vibration(
            length        = data.length,
            width         = data.width,
            height        = data.height,
            thickness     = data.thickness,
            mass          = data.mass,
            material_id   = data.material_id,
            bc_id         = data.bc_id,
            shape_id      = data.shape_id,
            damping_ratio = data.damping_ratio,
            operating_rpm = data.operating_rpm
        )
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/materials")
async def vibration_materials():
    return {
        "materials": [
            {"id": 0, "name": "Steel",     "E": "200 GPa", "density": "7850 kg/m³"},
            {"id": 1, "name": "Aluminum",  "E": "70 GPa",  "density": "2700 kg/m³"},
            {"id": 2, "name": "Titanium",  "E": "114 GPa", "density": "4500 kg/m³"},
            {"id": 3, "name": "Composite", "E": "150 GPa", "density": "1600 kg/m³"},
            {"id": 4, "name": "Cast Iron", "E": "170 GPa", "density": "7200 kg/m³"},
        ]
    }


@router.get("/boundary-conditions")
async def boundary_conditions():
    return {
        "boundary_conditions": [
            {"id": 0, "name": "Cantilever",      "description": "One end fixed"},
            {"id": 1, "name": "Simply Supported","description": "Both ends pinned"},
            {"id": 2, "name": "Fixed-Fixed",      "description": "Both ends clamped"},
            {"id": 3, "name": "Free-Free",        "description": "Both ends free"},
        ]
    }


@router.get("/info")
async def vibration_info():
    return {
        "module":      "Vibration & Modal Analysis",
        "method":      "Euler-Bernoulli Beam Theory + XGBoost ML",
        "description": "Predicts natural frequencies, resonance risk, Campbell diagram",
        "standards":   ["ISO 10816", "API 670", "VDI 2056"],
        "outputs": {
            "natural_frequencies": "First 4 mode frequencies (Hz)",
            "critical_speed":      "Critical speed (RPM)",
            "resonance_risk":      "Risk at operating speed",
            "DAF":                 "Dynamic amplification factor",
            "campbell_diagram":    "Frequency vs RPM diagram data",
            "recommendations":     "Design improvements"
        }
    }