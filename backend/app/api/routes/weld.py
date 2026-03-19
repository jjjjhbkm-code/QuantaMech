from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import Optional
from slowapi import Limiter
from slowapi.util import get_remote_address

router  = APIRouter()
limiter = Limiter(key_func=get_remote_address)


class WeldInput(BaseModel):
    joint_type:    Optional[int]   = 1
    throat_thick:  Optional[float] = 8.0
    weld_length:   Optional[float] = 100.0
    material_id:   Optional[int]   = 0
    electrode_id:  Optional[int]   = 0
    loading_type:  Optional[int]   = 0
    applied_force: Optional[float] = 50000.0
    preheat_temp:  Optional[float] = 0.0
    weld_passes:   Optional[int]   = 1
    weld_quality:  Optional[int]   = 2


@router.post("/train")
async def train_weld():
    try:
        from app.services.weld.engine import train_weld_model
        return train_weld_model()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze")
@limiter.limit("20/minute")
async def analyze_weld(request: Request, data: WeldInput):
    try:
        from app.services.weld.engine import analyze_weld
        return analyze_weld(
            joint_type    = data.joint_type,
            throat_thick  = data.throat_thick,
            weld_length   = data.weld_length,
            material_id   = data.material_id,
            electrode_id  = data.electrode_id,
            loading_type  = data.loading_type,
            applied_force = data.applied_force,
            preheat_temp  = data.preheat_temp,
            weld_passes   = data.weld_passes,
            weld_quality  = data.weld_quality
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/joint-types")
async def joint_types():
    return {
        "joint_types": [
            {"id": 0, "name": "Butt Joint",   "efficiency": "90%"},
            {"id": 1, "name": "Fillet Joint", "efficiency": "75%"},
            {"id": 2, "name": "Lap Joint",    "efficiency": "65%"},
            {"id": 3, "name": "T-Joint",      "efficiency": "80%"},
            {"id": 4, "name": "Corner Joint", "efficiency": "70%"},
        ]
    }


@router.get("/electrodes")
async def electrodes():
    return {
        "electrodes": [
            {"id": 0, "name": "E6013", "strength": "420 MPa", "use": "General mild steel"},
            {"id": 1, "name": "E7018", "strength": "490 MPa", "use": "Structural, low hydrogen"},
            {"id": 2, "name": "E308",  "strength": "520 MPa", "use": "Stainless steel"},
            {"id": 3, "name": "ER4043","strength": "280 MPa", "use": "Aluminum"},
        ]
    }