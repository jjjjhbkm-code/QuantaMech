import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)
N = 8000

# ── Input Features ─────────────────────────────────────────────
# Joint type (0=butt, 1=fillet, 2=lap, 3=T-joint, 4=corner)
joint_type      = np.random.randint(0, 5, N)

# Weld size (throat thickness mm)
throat_thick    = np.random.uniform(2, 30, N)

# Weld length (mm)
weld_length     = np.random.uniform(20, 500, N)

# Base material (0=mild steel, 1=SS, 2=aluminum, 3=high strength)
base_material   = np.random.randint(0, 4, N)

# Electrode (0=E6013, 1=E7018, 2=E308, 3=ER4043)
electrode       = np.random.randint(0, 4, N)

# Loading type (0=tension, 1=shear, 2=bending, 3=combined)
loading_type    = np.random.randint(0, 4, N)

# Applied force (N)
applied_force   = np.random.uniform(1000, 500000, N)

# Preheat temperature (°C)
preheat_temp    = np.random.uniform(0, 200, N)

# Number of passes
weld_passes     = np.random.randint(1, 5, N)

# Weld quality (0=poor, 1=average, 2=good, 3=excellent)
weld_quality    = np.random.randint(0, 4, N)

# ── Material Properties ────────────────────────────────────────
# Ultimate tensile strength (MPa)
Sut_base = {0: 420, 1: 520, 2: 200, 3: 700}
Sut = np.array([
    Sut_base[m] * np.random.uniform(0.9, 1.1)
    for m in base_material
])

# Electrode strength (MPa)
electrode_strength = {0: 420, 1: 490, 2: 520, 3: 280}
Se = np.array([electrode_strength[e] for e in electrode])

# ── Weld strength calculations ─────────────────────────────────
# Effective weld area (mm²)
weld_area = throat_thick * weld_length

# Joint efficiency factor
joint_eff = {0: 0.90, 1: 0.75, 2: 0.65, 3: 0.80, 4: 0.70}
eff = np.array([joint_eff[j] for j in joint_type])

# Quality factor
qual_factor = {0: 0.70, 1: 0.85, 2: 0.95, 3: 1.00}
qf = np.array([qual_factor[q] for q in weld_quality])

# Weld strength (N)
weld_strength = weld_area * Se * eff * qf

# Loading factor
load_factor = np.where(loading_type == 0, 1.0,
              np.where(loading_type == 1, 0.577,
              np.where(loading_type == 2, 0.75, 0.65)))

# Allowable load (N)
allowable_load = weld_strength * load_factor * 0.6  # factor of safety

# Safety factor
safety_factor = allowable_load / (applied_force + 1e-6)
safety_factor = np.clip(safety_factor, 0.1, 10)

# Stress in weld (MPa)
weld_stress = applied_force / (weld_area + 1e-6)

# HAZ width (mm)
haz_width = (
    2.0 +
    throat_thick * 0.3 +
    weld_passes * 0.5 +
    preheat_temp * 0.01
) * np.random.uniform(0.9, 1.1, N)

# Distortion risk (0=low, 1=medium, 2=high)
distortion = np.where(
    throat_thick > 15, 2,
    np.where(throat_thick > 8, 1, 0)
).astype(int)

# Failure probability (%)
fail_prob = np.where(
    safety_factor >= 2.5, np.random.uniform(0, 5, N),
    np.where(safety_factor >= 1.5, np.random.uniform(5, 20, N),
    np.where(safety_factor >= 1.0, np.random.uniform(20, 50, N),
    np.random.uniform(50, 95, N)))
)

# ── DataFrame ──────────────────────────────────────────────────
df = pd.DataFrame({
    "joint_type":      joint_type,
    "throat_thick":    throat_thick,
    "weld_length":     weld_length,
    "base_material":   base_material,
    "electrode":       electrode,
    "loading_type":    loading_type,
    "applied_force":   applied_force,
    "preheat_temp":    preheat_temp,
    "weld_passes":     weld_passes,
    "weld_quality":    weld_quality,
    "weld_area":       weld_area,
    "weld_strength":   weld_strength,
    "allowable_load":  allowable_load,
    "safety_factor":   safety_factor,
    "weld_stress":     weld_stress,
    "haz_width":       haz_width,
    "distortion_risk": distortion,
    "failure_prob_pct":fail_prob,
})

Path("../data/processed").mkdir(parents=True, exist_ok=True)
df.to_csv("../data/processed/weld_training_data.csv", index=False)
print(f"✅ Generated {N} weld training samples")
print(df[[
    "weld_strength", "safety_factor",
    "weld_stress", "failure_prob_pct"
]].describe())