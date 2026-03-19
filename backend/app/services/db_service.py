import uuid
import os
import base64
from pathlib import Path
from datetime import datetime
from app.utils.logger import get_logger

logger     = get_logger("db_service")
REPORT_DIR = Path(__file__).parent.parent.parent.parent / "data" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def save_analysis(db, pipeline_result: dict) -> str:
    """Save pipeline result to database."""
    if not db:
        logger.warning("No DB connection — skipping save")
        return None

    try:
        from app.models.cad_result import Analysis

        results  = pipeline_result.get("results", {})
        summary  = pipeline_result.get("pipeline_summary", {})
        cad      = results.get("cad", {})
        surr     = results.get("surrogate", {})
        fmea     = results.get("fmea", {})

        analysis = Analysis(
            component_name   = pipeline_result.get("component_name", "Component"),
            filename         = pipeline_result.get("filename", "unknown"),
            applied_load     = surr.get("input_parameters", {}).get("applied_load"),
            temperature      = surr.get("input_parameters", {}).get("temperature"),
            cad_result       = cad,
            surrogate_result = surr,
            pinn_result      = results.get("pinn"),
            fmea_result      = fmea,
            overall_risk     = fmea.get("summary", {}).get("overall_risk"),
            highest_rpn      = fmea.get("summary", {}).get("highest_rpn"),
            safety_factor    = surr.get("predictions", {}).get("safety_factor"),
            max_stress       = surr.get("predictions", {}).get("max_stress"),
            quality_grade    = cad.get("design_quality", {}).get("grade"),
            shape_type       = cad.get("shape_classification"),
            steps_completed  = summary.get("steps_completed", 0),
            total_time_sec   = summary.get("total_time_sec", 0),
            status           = pipeline_result.get("status", "unknown")
        )

        db.add(analysis)
        db.commit()
        db.refresh(analysis)

        analysis_id = str(analysis.id)
        logger.info(f"✅ Analysis saved: {analysis_id}")
        return analysis_id

    except Exception as e:
        logger.error(f"❌ Failed to save analysis: {e}")
        if db:
            db.rollback()
        return None


def save_pdf_report(
    db,
    analysis_id:    str,
    pdf_b64:        str,
    component_name: str
) -> str:
    """Save PDF report to disk and record in database."""
    if not pdf_b64:
        return None

    try:
        # Save PDF to disk
        filename  = f"{component_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filename  = "".join(c for c in filename if c.isalnum() or c in "._- ")
        filepath  = REPORT_DIR / filename

        pdf_bytes = base64.b64decode(pdf_b64)
        with open(filepath, "wb") as f:
            f.write(pdf_bytes)

        size_kb   = len(pdf_bytes) / 1024
        logger.info(f"✅ PDF saved: {filename} ({size_kb:.1f}KB)")

        # Save record to database
        if db:
            from app.models.cad_result import Report
            report = Report(
                analysis_id    = uuid.UUID(analysis_id) if analysis_id else uuid.uuid4(),
                component_name = component_name,
                pdf_path       = str(filepath),
                pdf_size_kb    = round(size_kb, 2)
            )
            db.add(report)
            db.commit()
            logger.info(f"✅ Report record saved to DB")

        return str(filepath)

    except Exception as e:
        logger.error(f"❌ Failed to save PDF: {e}")
        return None


def get_analysis_history(db, limit: int = 10) -> list:
    """Get recent analysis history."""
    if not db:
        return []

    try:
        from app.models.cad_result import Analysis
        analyses = db.query(Analysis)\
                     .order_by(Analysis.created_at.desc())\
                     .limit(limit)\
                     .all()

        return [{
            "id":             str(a.id),
            "component_name": a.component_name,
            "filename":       a.filename,
            "overall_risk":   a.overall_risk,
            "highest_rpn":    a.highest_rpn,
            "safety_factor":  a.safety_factor,
            "quality_grade":  a.quality_grade,
            "status":         a.status,
            "created_at":     a.created_at.isoformat()
        } for a in analyses]

    except Exception as e:
        logger.error(f"❌ Failed to get history: {e}")
        return []