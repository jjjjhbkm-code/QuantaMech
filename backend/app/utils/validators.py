from pathlib import Path
from app.utils.logger import get_logger

logger = get_logger("validator")


def validate_cad_file(
    file_bytes: bytes,
    filename:   str
) -> dict:
    """Validate uploaded CAD file."""
    errors   = []
    warnings = []

    # Check extension
    ext = Path(filename).suffix.lower()
    if ext not in [".stl", ".obj"]:
        errors.append(
            f"Unsupported format '{ext}'. Use .stl or .obj"
        )

    # Check file size
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > 50:
        errors.append(
            f"File too large: {size_mb:.1f}MB. Max 50MB"
        )
    
    elif size_mb < 0.0001:
        errors.append("File is empty or too small")      

    elif size_mb > 20:
        warnings.append(
            f"Large file ({size_mb:.1f}MB) may slow processing"
        )

    # Check STL magic bytes
    if ext == ".stl" and len(file_bytes) > 5:
        # Binary STL starts with 80-byte header
        is_binary = not file_bytes[:5].startswith(b"solid")
        if not is_binary and len(file_bytes) < 100:
            warnings.append("ASCII STL detected — consider binary for speed")

    return {
        "valid":    len(errors) == 0,
        "errors":   errors,
        "warnings": warnings,
        "size_mb":  round(size_mb, 3),
        "format":   ext.upper().strip(".")
    }


def validate_pipeline_params(
    applied_load:   float,
    temperature:    float,
    component_name: str
) -> dict:
    """Validate pipeline input parameters."""
    errors   = []
    warnings = []
    fixed    = {}

    # Load validation
    if applied_load <= 0:
        errors.append("applied_load must be > 0 N")
    elif applied_load > 1_000_000:
        warnings.append("Very high load — results may be unrealistic")
    elif applied_load < 1:
        warnings.append("Very low load — consider realistic values")

    # Temperature validation
    if temperature < -273.15:
        errors.append("Temperature below absolute zero")
    elif temperature > 1500:
        warnings.append("Very high temperature — material properties may change")
    elif temperature < -50:
        warnings.append("Very low temperature — check material specs")

    # Component name
    if not component_name or len(component_name.strip()) == 0:
        fixed["component_name"] = "Component"
        warnings.append("Empty component name — using default")
    elif len(component_name) > 100:
        fixed["component_name"] = component_name[:100]
        warnings.append("Component name truncated to 100 chars")

    return {
        "valid":    len(errors) == 0,
        "errors":   errors,
        "warnings": warnings,
        "fixed":    fixed
    }