from fastapi import APIRouter, HTTPException, Request, UploadFile, File
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
from slowapi import Limiter
from slowapi.util import get_remote_address

router  = APIRouter()
limiter = Limiter(key_func=get_remote_address)


class CostInput(BaseModel):
    volume:          Optional[float] = 150000
    surface_area:    Optional[float] = 34000
    length:          Optional[float] = 100
    complexity:      Optional[int]   = 1
    hole_count:      Optional[int]   = 0
    thin_walls:      Optional[int]   = 0
    tolerance_grade: Optional[int]   = 1
    quantity:        Optional[int]   = 1
    material_id:     Optional[int]   = 0
    process_id:      Optional[int]   = 1


@router.get("/template")
async def download_template():
    """
    Download CSV template for client to fill with their cost data.
    """
    from pathlib import Path
    import pandas as pd

    template_path = Path("../data/client_cost_template.csv")
    template_path.parent.mkdir(parents=True, exist_ok=True)

    # Create template if not exists
    if not template_path.exists():
        data = {
            "volume":          [150000, 225000, 50000,  800000, 30000 ],
            "surface_area":    [34000,  27000,  15000,  120000, 8000  ],
            "length":          [100,    150,    50,     300,    30    ],
            "complexity":      [1,      2,      0,      3,      1     ],
            "hole_count":      [2,      3,      0,      5,      1     ],
            "thin_walls":      [0,      0,      0,      1,      0     ],
            "tolerance_grade": [1,      1,      0,      2,      1     ],
            "quantity":        [1,      100,    50,     10,     500   ],
            "material_id":     [0,      0,      2,      1,      0     ],
            "process_id":      [1,      1,      0,      2,      1     ],
            "material_cost":   [245,    380,    95,     1200,   65    ],
            "machining_cost":  [1840,   2200,   450,    8500,   380   ],
            "setup_cost":      [650,    800,    200,    2500,   150   ],
            "total_per_piece": [3282,   4100,   850,    15000,  720   ]
        }
        pd.DataFrame(data).to_csv(template_path, index=False)

    return FileResponse(
        path         = str(template_path),
        filename     = "quantamech_cost_template.csv",
        media_type   = "text/csv"
    )


@router.post("/upload-data")
async def upload_client_data(file: UploadFile = File(...)):
    """
    Client uploads their real cost data CSV.
    Must follow the template format from GET /cost/template
    """
    try:
        if not file.filename.endswith(".csv"):
            raise HTTPException(
                status_code = 400,
                detail      = "Only CSV files accepted. Download template from GET /cost/template"
            )

        file_bytes = await file.read()

        from app.services.cost_estimator.engine import save_client_data
        result = save_client_data(file_bytes, file.filename)

        if result["status"] == "error":
            raise HTTPException(status_code=422, detail=result)

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/train")
async def train_cost():
    """Train cost model on uploaded client data."""
    try:
        from app.services.cost_estimator.engine import train_cost_model
        result = train_cost_model()
        if result.get("status") == "error":
            raise HTTPException(status_code=400, detail=result["message"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/estimate")
@limiter.limit("20/minute")
async def estimate_cost(request: Request, data: CostInput):
    """Estimate manufacturing cost from part parameters."""
    try:
        from app.services.cost_estimator.engine import estimate_cost
        result = estimate_cost(
            volume          = data.volume,
            surface_area    = data.surface_area,
            length          = data.length,
            complexity      = data.complexity,
            hole_count      = data.hole_count,
            thin_walls      = data.thin_walls,
            tolerance_grade = data.tolerance_grade,
            quantity        = data.quantity,
            material_id     = data.material_id,
            process_id      = data.process_id
        )
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/data-status")
async def data_status():
    """Check if client data has been uploaded."""
    from pathlib import Path
    import pandas as pd

    client_path = Path("../data/client_cost_data.csv")
    model_path  = Path("../data/models/cost_models.pkl")

    if client_path.exists():
        df = pd.read_csv(client_path)
        return {
            "data_uploaded":   True,
            "rows":            len(df),
            "model_trained":   model_path.exists(),
            "next_step":       "Call POST /cost/train" if not model_path.exists() else "Ready to estimate!",
            "columns":         list(df.columns)
        }
    return {
        "data_uploaded": False,
        "model_trained": False,
        "next_step":     "Download template from GET /cost/template, fill with your data, upload via POST /cost/upload-data"
    }


@router.get("/materials")
async def list_materials():
    return {
        "materials": [
            {"id": 0, "name": "Mild Steel",      "cost_per_kg": "₹55",   "density": "7850 kg/m³"},
            {"id": 1, "name": "Stainless Steel", "cost_per_kg": "₹180",  "density": "8000 kg/m³"},
            {"id": 2, "name": "Aluminum",        "cost_per_kg": "₹220",  "density": "2700 kg/m³"},
            {"id": 3, "name": "Titanium",        "cost_per_kg": "₹4500", "density": "4500 kg/m³"},
            {"id": 4, "name": "Brass",           "cost_per_kg": "₹550",  "density": "8500 kg/m³"},
        ]
    }


@router.get("/processes")
async def list_processes():
    return {
        "processes": [
            {"id": 0, "name": "CNC Turning", "rate": "₹800/hr",  "best_for": "Shafts, rods"    },
            {"id": 1, "name": "CNC Milling", "rate": "₹1000/hr", "best_for": "Blocks, plates"  },
            {"id": 2, "name": "Grinding",    "rate": "₹1500/hr", "best_for": "High precision"   },
            {"id": 3, "name": "EDM",         "rate": "₹2500/hr", "best_for": "Complex shapes"   },
            {"id": 4, "name": "Die Casting", "rate": "₹600/hr",  "best_for": "High volume"      },
        ]
    }