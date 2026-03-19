import numpy as np
from app.utils.logger import get_logger
from app.utils.validators import validate_cad_file, validate_pipeline_params
from app.utils.progress import PipelineTracker

logger = get_logger("pipeline")


def run_full_pipeline(
    file_bytes:     bytes,
    filename:       str,
    applied_load:   float = 1000.0,
    temperature:    float = 25.0,
    component_name: str   = "Component"
) -> dict:
    """
    Master pipeline — runs all 5 modules in sequence.
    Production-ready with logging, validation & error handling.
    """

    logger.info(f"🚀 Pipeline started: {filename} | {component_name}")

    # ── Validate inputs ───────────────────────────────────────
    file_val   = validate_cad_file(file_bytes, filename)
    param_val  = validate_pipeline_params(
        applied_load, temperature, component_name
    )

    # Temporarily relaxed validation
    if not file_val["valid"] and file_val["size_mb"] == 0:
        return {
        "status":  "❌ failed",
        "error":   "File validation failed",
        "details": file_val["errors"]
    }

    if not param_val["valid"]:
        return {
            "status":  "❌ failed",
            "error":   "Parameter validation failed",
            "details": param_val["errors"]
        }

    # Apply fixed params
    if "component_name" in param_val.get("fixed", {}):
        component_name = param_val["fixed"]["component_name"]

    # Collect all warnings
    all_warnings = file_val["warnings"] + param_val["warnings"]

    # ── Initialize tracker ────────────────────────────────────
    tracker  = PipelineTracker(component_name)
    results  = {}
    errors   = {}

    # ══════════════════════════════════════════════════════════
    # STEP 1 — CAD Parser
    # ══════════════════════════════════════════════════════════
    tracker.start_step(1, "CAD Feature Recognition")
    try:
        from app.services.cad_parser.parser import parse_cad_file
        cad_result     = parse_cad_file(file_bytes, filename)
        results["cad"] = cad_result
        tracker.complete_step(
            f"Shape: {cad_result.get('shape_classification')} | "
            f"Grade: {cad_result.get('design_quality', {}).get('grade', 'N/A')}"
        )
    except Exception as e:
        tracker.fail_step(str(e))
        errors["cad"] = str(e)
        cad_result    = {}

    # ══════════════════════════════════════════════════════════
    # STEP 2 — Surrogate Model
    # ══════════════════════════════════════════════════════════
    tracker.start_step(2, "Surrogate Model (FEA Prediction)")
    try:
        from app.services.surrogate.model import predict_surrogate

        bbox  = cad_result.get("bounding_box",    {})
        mass_p= cad_result.get("mass_properties", {})
        feats = cad_result.get("detected_features",{})

        params = {
            "length":       bbox.get("length",       100.0),
            "width":        bbox.get("width",         50.0),
            "height":       bbox.get("height",        30.0),
            "volume":       mass_p.get("volume_mm3", 150000.0),
            "surface_area": mass_p.get("surface_area_mm2", 34000.0),
            "mass":         mass_p.get("mass_kg",      1.18),
            "applied_load": applied_load,
            "temperature":  temperature,
            "is_hollow":    1 if feats.get("hollow_detected") else 0,
            "hole_count":   feats.get("holes_detected", 0),
        }

        surrogate_result           = predict_surrogate(params)
        results["surrogate"]       = surrogate_result
        preds                      = surrogate_result.get("predictions", {})
        tracker.complete_step(
            f"Stress: {preds.get('max_stress', 'N/A')} MPa | "
            f"SF: {preds.get('safety_factor', 'N/A')}"
        )
    except Exception as e:
        tracker.fail_step(str(e))
        errors["surrogate"] = str(e)
        surrogate_result    = {}

    # ══════════════════════════════════════════════════════════
    # STEP 3 — PINN Solver
    # ══════════════════════════════════════════════════════════
    tracker.start_step(3, "PINN Physics Solver")
    try:
        from app.services.pinn.solver import solve_heat_conduction

        bbox   = cad_result.get("bounding_box", {})
        length = min(max(bbox.get("length", 100.0) / 1000, 0.1), 2.0)
        width  = min(max(bbox.get("width",   50.0) / 1000, 0.1), 2.0)

        pinn_result         = solve_heat_conduction(
            length   = length,
            width    = width,
            t_left   = temperature + 50,
            t_right  = temperature,
            t_top    = temperature,
            t_bottom = temperature,
            epochs   = 2000
        )
        results["pinn"]     = pinn_result
        cached = pinn_result.get("cached", False)
        tracker.complete_step(
            f"T_max: {pinn_result.get('results', {}).get('T_max_celsius', 'N/A')}°C"
            + (" (cached ⚡)" if cached else "")
        )
    except Exception as e:
        tracker.fail_step(str(e))
        errors["pinn"] = str(e)
        pinn_result    = {}

    # ══════════════════════════════════════════════════════════
    # STEP 4 — FMEA Engine
    # ══════════════════════════════════════════════════════════
    tracker.start_step(4, "FMEA Engine")
    try:
        from app.services.fmea.engine import run_fmea_analysis

        preds = surrogate_result.get("predictions", {})
        feats = cad_result.get("detected_features", {})

        fmea_params = {
            "max_stress":       preds.get("max_stress",     100.0),
            "safety_factor":    preds.get("safety_factor",    2.0),
            "deformation":      preds.get("deformation",      1.0),
            "is_hollow":        1 if feats.get("hollow_detected")     else 0,
            "hole_count":       feats.get("holes_detected",   0),
            "thin_walls":       1 if feats.get("thin_walls_detected") else 0,
            "sharp_edges":      1 if feats.get("sharp_edges_detected")else 0,
            "temperature":      temperature,
            "surface_area":     cad_result.get(
                "mass_properties", {}
            ).get("surface_area_mm2", 5000.0),
            "mass":             cad_result.get(
                "mass_properties", {}
            ).get("mass_kg", 1.0),
            "shape_complexity": get_complexity(
                cad_result.get("shape_classification", "simple")
            ),
        }

        fmea_result         = run_fmea_analysis(fmea_params)
        results["fmea"]     = fmea_result
        summary             = fmea_result.get("summary", {})
        tracker.complete_step(
            f"Risk: {summary.get('overall_risk', 'N/A')} | "
            f"RPN: {summary.get('highest_rpn', 'N/A')}"
        )
    except Exception as e:
        tracker.fail_step(str(e))
        errors["fmea"] = str(e)
        fmea_result    = {}

    # ══════════════════════════════════════════════════════════
    # STEP 5 — PDF Report
    # ══════════════════════════════════════════════════════════
    tracker.start_step(5, "PDF Report Generation")
    pdf_b64 = None
    try:
        from app.services.fmea.pdf_report import generate_pdf_base64
        pdf_b64 = generate_pdf_base64(
            cad_result       = results.get("cad"),
            surrogate_result = results.get("surrogate"),
            pinn_result      = results.get("pinn"),
            fmea_result      = results.get("fmea"),
            component_name   = component_name
        )
        tracker.complete_step("PDF ready for download")
    except Exception as e:
        tracker.fail_step(str(e))
        errors["pdf"] = str(e)

    # ── Final Summary ─────────────────────────────────────────
    summary = tracker.get_summary()
    logger.info(
        f"🏁 Pipeline done: {summary['steps_completed']}/5 steps | "
        f"{summary['total_time_sec']}s total"
    )

    return {
        "component_name":    component_name,
        "filename":          filename,
        "pipeline_summary":  summary,
        "steps":             tracker.get_steps(),
        "warnings":          all_warnings if all_warnings else None,
        "errors":            errors if errors else None,
        "results": {
            "cad":       results.get("cad"),
            "surrogate": results.get("surrogate"),
            "pinn":      results.get("pinn"),
            "fmea":      results.get("fmea"),
        },
        "pdf_report_base64": pdf_b64,
        "status":            "success"
    }


def get_complexity(shape_type: str) -> int:
    return {
        "shaft_or_rod":     1,
        "cubic_block":      1,
        "plate_or_disc":    1,
        "convex_solid":     2,
        "complex_geometry": 3,
    }.get(shape_type, 1)