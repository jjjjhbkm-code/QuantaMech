from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.cad_parser.parser import parse_cad_file

router = APIRouter()

ALLOWED_EXTENSIONS = {".stl", ".obj"}
MAX_FILE_SIZE_MB = 50

@router.post("/parse")
async def parse_cad(file: UploadFile = File(...)):
    """
    Upload a CAD file (.stl or .obj) and extract geometric features.
    """
    # Validate extension
    filename = file.filename.lower()
    if not any(filename.endswith(ext) for ext in ALLOWED_EXTENSIONS):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: .stl or .obj"
        )

    # Read file bytes
    file_bytes = await file.read()

    # Validate size
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=400,
            detail=f"File too large: {size_mb:.1f}MB. Max: {MAX_FILE_SIZE_MB}MB"
        )

    # Parse
    try:
        result = parse_cad_file(file_bytes, file.filename)
        return result
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parsing failed: {str(e)}")


@router.get("/supported-formats")
async def supported_formats():
    return {
        "formats": ["STL", "OBJ"],
        "max_size_mb": MAX_FILE_SIZE_MB,
        "notes": "Binary and ASCII STL both supported"
    }