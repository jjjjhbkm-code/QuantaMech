import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)
N = 5000  # number of samples

# ── Input Features (geometry + load conditions) ──────────────
length      = np.random.uniform(10, 500, N)       # mm
width       = np.random.uniform(10, 200, N)        # mm
height      = np.random.uniform(5, 150, N)         # mm
volume      = length * width * height              # mm³
surface_area= 2 * (length*width + width*height + height*length)
mass        = volume * 7850 * 1e-9                 # kg (steel)
applied_load= np.random.uniform(100, 50000, N)     # N
temperature = np.random.uniform(20, 300, N)        # °C
is_hollow   = np.random.randint(0, 2, N)           # 0 or 1
hole_count  = np.random.randint(0, 8, N)           # number of holes

# ── Output Targets (physics-based approximations) ─────────────
E = 200e3  # Young's modulus steel MPa

# Max stress (MPa) — simplified beam bending formula
moment_arm   = length / 2
section_mod  = (width * height**2) / 6
max_stress   = (applied_load * moment_arm) / (section_mod + 1e-6)
max_stress  += np.random.normal(0, max_stress * 0.05, N)  # 5% noise
max_stress   = np.clip(max_stress, 0, 1000)

# Max deformation (mm) — simplified cantilever
I            = (width * height**3) / 12
deformation  = (applied_load * length**3) / (3 * E * I + 1e-6)
deformation += np.random.normal(0, deformation * 0.05, N)
deformation  = np.clip(deformation, 0, 50)

# Safety factor (yield strength steel = 250 MPa)
yield_strength = 250
safety_factor  = yield_strength / (max_stress + 1e-6)
safety_factor  = np.clip(safety_factor, 0.1, 10)

# Natural frequency (Hz) — simplified
nat_frequency  = (1/(2*np.pi)) * np.sqrt(E * 1e6 / (mass + 1e-6))
nat_frequency  = np.clip(nat_frequency + np.random.normal(0, 5, N), 1, 1000)

# ── Assemble DataFrame ────────────────────────────────────────
df = pd.DataFrame({
    # Inputs
    "length":       length,
    "width":        width,
    "height":       height,
    "volume":       volume,
    "surface_area": surface_area,
    "mass":         mass,
    "applied_load": applied_load,
    "temperature":  temperature,
    "is_hollow":    is_hollow,
    "hole_count":   hole_count,
    # Outputs
    "max_stress":   max_stress,
    "deformation":  deformation,
    "safety_factor":safety_factor,
    "nat_frequency":nat_frequency,
})

Path("../data/processed").mkdir(parents=True, exist_ok=True)
df.to_csv("../data/processed/surrogate_training_data.csv", index=False)
print(f"✅ Generated {N} training samples")
print(df.describe())