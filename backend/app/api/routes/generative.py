from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import numpy as np

router = APIRouter()


class GenerativeInput(BaseModel):
    nelx:            Optional[int]   = 60
    nely:            Optional[int]   = 30
    volume_fraction: Optional[float] = 0.4
    penalty:         Optional[float] = 3.0
    min_density:     Optional[float] = 1.5
    load_case:       Optional[str]   = "cantilever"
    max_iterations:  Optional[int]   = 50


class VariantsInput(BaseModel):
    nelx:            Optional[int]   = 40
    nely:            Optional[int]   = 20
    volume_fraction: Optional[float] = 0.4
    n_variants:      Optional[int]   = 4
    load_case:       Optional[str]   = "cantilever"
    max_iterations:  Optional[int]   = 30


@router.post("/optimize")
async def optimize_topology(data: GenerativeInput):
    try:
        from app.services.generative.optimizer import simp_topology_optimization
        result = simp_topology_optimization(
            nelx            = data.nelx,
            nely            = data.nely,
            volume_fraction = data.volume_fraction,
            penalty         = data.penalty,
            min_density     = data.min_density,
            load_case       = data.load_case,
            max_iterations  = data.max_iterations
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/variants")
async def generate_variants(data: VariantsInput):
    try:
        from app.services.generative.optimizer import simp_topology_optimization
        from app.services.generative.vae import generate_design_variants

        # Step 1 — Run SIMP
        print("Running SIMP optimization...")
        simp_result = simp_topology_optimization(
            nelx            = data.nelx,
            nely            = data.nely,
            volume_fraction = data.volume_fraction,
            load_case       = data.load_case,
            max_iterations  = data.max_iterations
        )

        # Step 2 — Extract density field
        # find the density field key
        density_key = None
        for key in ["density_field", "x", "design", "result", "density"]:
            if key in simp_result:
                density_key = key
                break

        if density_key:
            base_design = np.array(simp_result[density_key])
        else:
            # fallback random design
            base_design = np.random.rand(data.nely, data.nelx)

        # Step 3 — Generate variants with VAE
        print("Generating VAE variants...")
        variants = generate_design_variants(
            base_design = base_design,
            nely        = data.nely,
            nelx        = data.nelx,
            n_variants  = data.n_variants,
            volfrac     = data.volume_fraction
        )

        return {
            "simp_result":   simp_result,
            "vae_variants":  variants,
            "total_designs": data.n_variants + 1,
            "status":        "success"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/load-cases")
async def list_load_cases():
    return {
        "available_load_cases": [
            {
                "name":        "cantilever",
                "description": "Fixed left wall, point load at right middle",
                "use_case":    "Beams, brackets, shelves"
            },
            {
                "name":        "bridge",
                "description": "Fixed bottom corners, distributed load on top",
                "use_case":    "Bridges, platforms, floors"
            }
        ]
    }