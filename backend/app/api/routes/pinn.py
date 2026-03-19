from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter()


class HeatInput(BaseModel):
    length:    Optional[float] = 1.0
    width:     Optional[float] = 1.0
    t_left:    Optional[float] = 100.0
    t_right:   Optional[float] = 0.0
    t_top:     Optional[float] = 0.0
    t_bottom:  Optional[float] = 0.0
    epochs:    Optional[int]   = 5000


class FluidInput(BaseModel):
    viscosity:      Optional[float] = 0.001
    pressure_grad:  Optional[float] = -1.0
    channel_height: Optional[float] = 0.1
    epochs:         Optional[int]   = 3000


@router.post("/heat")
async def solve_heat(data: HeatInput):
    try:
        from app.services.pinn.solver import solve_heat_conduction
        result = solve_heat_conduction(
            length   = data.length,
            width    = data.width,
            t_left   = data.t_left,
            t_right  = data.t_right,
            t_top    = data.t_top,
            t_bottom = data.t_bottom,
            epochs   = data.epochs
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/fluid")
async def solve_fluid(data: FluidInput):
    try:
        from app.services.pinn.solver import solve_fluid_flow
        result = solve_fluid_flow(
            viscosity     = data.viscosity,
            pressure_grad = data.pressure_grad,
            channel_height= data.channel_height,
            epochs        = data.epochs
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/problems")
async def list_problems():
    return {
        "available_problems": [
            {
                "name":     "heat_conduction",
                "endpoint": "/api/v1/pinn/heat",
                "equation": "∇²T = 0",
                "type":     "2D Steady-state"
            },
            {
                "name":     "fluid_flow",
                "endpoint": "/api/v1/pinn/fluid",
                "equation": "μ·d²u/dy² = dP/dx",
                "type":     "1D Poiseuille Flow"
            }
        ]
    }


@router.delete("/cache/clear")
async def clear_pinn_cache():
    try:
        from app.services.pinn.cache import clear_cache
        count = clear_cache()
        return {
            "message": f"Cleared {count} cached results",
            "status":  "success"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cache/status")
async def cache_status():
    try:
        from app.services.pinn.cache import CACHE_DIR
        files = list(CACHE_DIR.glob("*.json"))
        return {
            "cached_results": len(files),
            "cache_dir":      str(CACHE_DIR)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))