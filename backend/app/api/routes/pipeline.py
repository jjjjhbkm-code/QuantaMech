from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Depends, Request
from fastapi.responses import Response
from app.core.database import get_db
from slowapi import Limiter
from slowapi.util import get_remote_address
from typing import Optional
import base64

router  = APIRouter()
limiter = Limiter(key_func=get_remote_address)


@router.post("/analyze")
@limiter.limit("5/minute")
async def full_pipeline(
    request:        Request,
    file:           UploadFile = File(...),
    applied_load:   float      = Form(1000.0),
    temperature:    float      = Form(25.0),
    component_name: str        = Form("Component"),
    db                         = Depends(get_db)
):
    try:
        from app.services.pipeline import run_full_pipeline
        from app.services.db_service import save_analysis, save_pdf_report

        filename = file.filename.lower()
        if not any(filename.endswith(ext) for ext in [".stl", ".obj"]):
            raise HTTPException(status_code=400, detail="Invalid file. Use .stl or .obj")

        file_bytes  = await file.read()
        result      = run_full_pipeline(
            file_bytes     = file_bytes,
            filename       = file.filename,
            applied_load   = applied_load,
            temperature    = temperature,
            component_name = component_name
        )

        analysis_id = save_analysis(db, result)
        if analysis_id:
            result["analysis_id"] = analysis_id

        if result.get("pdf_report_base64"):
            pdf_path = save_pdf_report(
                db, analysis_id,
                result["pdf_report_base64"],
                component_name
            )
            if pdf_path:
                result["pdf_saved_path"] = pdf_path

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze/download-pdf")
@limiter.limit("5/minute")
async def full_pipeline_pdf(
    request:        Request,
    file:           UploadFile = File(...),
    applied_load:   float      = Form(1000.0),
    temperature:    float      = Form(25.0),
    component_name: str        = Form("Component"),
    db                         = Depends(get_db)
):
    try:
        from app.services.pipeline import run_full_pipeline
        from app.services.db_service import save_analysis, save_pdf_report

        file_bytes  = await file.read()
        result      = run_full_pipeline(
            file_bytes     = file_bytes,
            filename       = file.filename,
            applied_load   = applied_load,
            temperature    = temperature,
            component_name = component_name
        )

        analysis_id = save_analysis(db, result)
        if result.get("pdf_report_base64"):
            save_pdf_report(
                db, analysis_id,
                result["pdf_report_base64"],
                component_name
            )

        pdf_b64 = result.get("pdf_report_base64")
        if not pdf_b64:
            raise HTTPException(status_code=500, detail="PDF generation failed")

        pdf_bytes = base64.b64decode(pdf_b64)
        return Response(
            content    = pdf_bytes,
            media_type = "application/pdf",
            headers    = {"Content-Disposition": f"attachment; filename=quantamech_{component_name}.pdf"}
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history")
@limiter.limit("20/minute")
async def get_history(
    request: Request,
    limit:   int = 10,
    db           = Depends(get_db)
):
    try:
        from app.services.db_service import get_analysis_history
        history = get_analysis_history(db, limit)
        return {"total": len(history), "history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analysis/{analysis_id}")
@limiter.limit("20/minute")
async def get_analysis(
    request:     Request,
    analysis_id: str,
    db           = Depends(get_db)
):
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")

        from app.models.cad_result import Analysis
        import uuid

        analysis = db.query(Analysis).filter(
            Analysis.id == uuid.UUID(analysis_id)
        ).first()

        if not analysis:
            raise HTTPException(status_code=404, detail=f"Analysis {analysis_id} not found")

        return {
            "id":               str(analysis.id),
            "component_name":   analysis.component_name,
            "filename":         analysis.filename,
            "overall_risk":     analysis.overall_risk,
            "highest_rpn":      analysis.highest_rpn,
            "safety_factor":    analysis.safety_factor,
            "max_stress":       analysis.max_stress,
            "quality_grade":    analysis.quality_grade,
            "shape_type":       analysis.shape_type,
            "status":           analysis.status,
            "created_at":       analysis.created_at.isoformat(),
            "cad_result":       analysis.cad_result,
            "surrogate_result": analysis.surrogate_result,
            "fmea_result":      analysis.fmea_result,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
@limiter.limit("30/minute")
async def pipeline_status(request: Request):
    from pathlib import Path
    surrogate_trained = Path("../data/models/surrogate_model.pkl").exists()
    fmea_trained      = Path("../data/models/fmea_classifier.pkl").exists()

    return {
        "modules": {
            "cad_parser":  "✅ Ready",
            "surrogate":   "✅ Trained" if surrogate_trained else "❌ Not trained",
            "pinn":        "✅ Ready (trains on demand)",
            "generative":  "✅ Ready",
            "fmea":        "✅ Trained" if fmea_trained else "❌ Not trained",
        },
        "pipeline": "✅ Ready" if (surrogate_trained and fmea_trained) else "⚠️ Train models first",
        "endpoints": {
            "full_analysis": "POST /api/v1/pipeline/analyze",
            "download_pdf":  "POST /api/v1/pipeline/analyze/download-pdf",
            "history":       "GET  /api/v1/pipeline/history",
            "status":        "GET  /api/v1/pipeline/status"
        }
    }