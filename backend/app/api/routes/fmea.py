from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional
import base64

router = APIRouter()


class FMEAInput(BaseModel):
    max_stress:       Optional[float] = 100.0
    safety_factor:    Optional[float] = 2.0
    deformation:      Optional[float] = 1.0
    is_hollow:        Optional[int]   = 0
    hole_count:       Optional[int]   = 0
    thin_walls:       Optional[int]   = 0
    sharp_edges:      Optional[int]   = 0
    temperature:      Optional[float] = 25.0
    surface_area:     Optional[float] = 5000.0
    mass:             Optional[float] = 1.0
    shape_complexity: Optional[int]   = 1


class ReportInput(BaseModel):
    cad_result:       Optional[dict] = None
    surrogate_result: Optional[dict] = None
    pinn_result:      Optional[dict] = None
    fmea_result:      Optional[dict] = None
    component_name:   Optional[str]  = "Component"


@router.post("/train")
async def train_fmea():
    try:
        from app.services.fmea.engine import train_fmea_models
        result = train_fmea_models()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze")
async def fmea_analyze(data: FMEAInput):
    try:
        from app.services.fmea.engine import run_fmea_analysis
        result = run_fmea_analysis(data.model_dump())
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/failure-modes")
async def list_failure_modes():
    return {
        "failure_modes": [
            {"id": 0, "name": "Fatigue Crack"},
            {"id": 1, "name": "Yielding"},
            {"id": 2, "name": "Buckling"},
            {"id": 3, "name": "Corrosion"},
            {"id": 4, "name": "Fracture"}
        ],
        "rpn_risk_levels": {
            "LOW":      "RPN < 60",
            "MEDIUM":   "RPN 60-119",
            "HIGH":     "RPN 120-199",
            "CRITICAL": "RPN >= 200"
        }
    }


@router.post("/report/pdf")
async def generate_pdf_report(data: ReportInput):
    try:
        from app.services.fmea.pdf_report import generate_pdf_base64
        pdf_b64   = generate_pdf_base64(
            cad_result       = data.cad_result,
            surrogate_result = data.surrogate_result,
            pinn_result      = data.pinn_result,
            fmea_result      = data.fmea_result,
            component_name   = data.component_name
        )
        pdf_bytes = base64.b64decode(pdf_b64)
        return Response(
            content    = pdf_bytes,
            media_type = "application/pdf",
            headers    = {
                "Content-Disposition":
                "attachment; filename=QuantaMech_report.pdf"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    