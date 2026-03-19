from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.services.surrogate.model import (
    train_surrogate_model,
    predict_surrogate
)

router = APIRouter()

class SurrogateInput(BaseModel):
    length:       Optional[float] = 100.0
    width:        Optional[float] = 50.0
    height:       Optional[float] = 30.0
    volume:       Optional[float] = None
    surface_area: Optional[float] = None
    mass:         Optional[float] = None
    applied_load: Optional[float] = 1000.0
    temperature:  Optional[float] = 25.0
    is_hollow:    Optional[int]   = 0
    hole_count:   Optional[int]   = 0


@router.post("/train")
async def train_model():
    """Train the surrogate model on simulation dataset."""
    try:
        result = train_surrogate_model()
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/predict")
async def surrogate_predict(data: SurrogateInput):
    """Predict FEA results using trained surrogate model."""
    try:
        params = data.model_dump()

        # Auto-compute volume/area/mass if not provided
        if not params.get("volume"):
            params["volume"] = params["length"] * params["width"] * params["height"]
        if not params.get("surface_area"):
            l, w, h = params["length"], params["width"], params["height"]
            params["surface_area"] = 2 * (l*w + w*h + h*l)
        if not params.get("mass"):
            params["mass"] = params["volume"] * 7850 * 1e-9

        result = predict_surrogate(params)
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def model_status():
    """Check if surrogate model is trained."""
    from pathlib import Path
    model_path = Path("../data/models/surrogate_model.pkl")
    return {
        "model_trained": model_path.exists(),
        "model_path":    str(model_path)
    }