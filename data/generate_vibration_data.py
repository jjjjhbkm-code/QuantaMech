import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)
N = 10000

# ── Input Features ─────────────────────────────────────────────
length      = np.random.uniform(10, 1000, N)     # mm
width       = np.random.uniform(5, 500, N)       # mm
height      = np.random.uniform(5, 300, N)       # mm
thickness   = np.random.uniform(1, 50, N)        # mm (for plates)
mass        = np.random.uniform(0.01, 500, N)    # kg

# Material (0=steel, 1=aluminum, 2=titanium, 3=composite, 4=cast iron)
material    = np.random.randint(0, 5, N)

# Boundary condition (0=cantilever, 1=simply supported, 2=fixed-fixed, 3=free-free)
bc          = np.random.randint(0, 4, N)

# Shape (0=beam, 1=plate, 2=shaft, 3=frame, 4=shell)
shape       = np.random.randint(0, 5, N)

# Damping ratio
damping     = np.random.uniform(0.01, 0.15, N)

# Operating RPM
rpm         = np.random.uniform(100, 10000, N)

# ── Material Properties ────────────────────────────────────────
E_vals      = {0: 200e9, 1: 70e9, 2: 114e9, 3: 150e9, 4: 170e9}  # Pa
rho_vals    = {0: 7850,  1: 2700, 2: 4500,  3: 1600,  4: 7200}    # kg/m³
nu_vals     = {0: 0.30,  1: 0.33, 2: 0.34,  3: 0.30,  4: 0.26}

E           = np.array([E_vals[m]   * np.random.uniform(0.95, 1.05) for m in material])
rho         = np.array([rho_vals[m] * np.random.uniform(0.95, 1.05) for m in material])

# ── Natural Frequencies (Analytical formulas) ─────────────────
L           = length  / 1000  # mm to m
W           = width   / 1000
H           = height  / 1000
T           = thickness / 1000

# Moment of inertia
I           = (W * H**3) / 12  # m⁴

# Cross-sectional area
A           = W * H            # m²

# BC factors (β*L values for first 4 modes)
bc_factors  = {
    0: [1.875, 4.694, 7.855, 10.996],  # Cantilever
    1: [3.142, 6.283, 9.425, 12.566],  # Simply supported (π, 2π, 3π, 4π)
    2: [4.730, 7.853, 10.996, 14.137], # Fixed-Fixed
    3: [0,     3.142, 6.283, 9.425]    # Free-Free
}

# Natural frequencies for beam (Hz)
fn_modes    = []
for mode in range(4):
    beta_L  = np.array([bc_factors[b][mode] for b in bc])
    fn      = (beta_L**2 / (2 * np.pi * L**2)) * np.sqrt(
        E * I / (rho * A * mass / (rho * A * L) + 1e-10)
    )
    fn      = np.clip(fn * np.random.uniform(0.85, 1.15, N), 0.1, 100000)
    fn_modes.append(fn)

fn1, fn2, fn3, fn4 = fn_modes

# Critical speed (RPM) = 60 * fn1
critical_rpm    = fn1 * 60
resonance_risk  = np.abs(rpm - critical_rpm) / (critical_rpm + 1e-10)
has_resonance   = (resonance_risk < 0.1).astype(int)

# Damped natural frequency
fn1_damped      = fn1 * np.sqrt(1 - damping**2)

# Dynamic amplification factor
DAF             = 1 / np.sqrt(
    (1 - (rpm/60/fn1)**2)**2 +
    (2*damping*rpm/60/fn1)**2 + 1e-10
)
DAF             = np.clip(DAF, 1, 50)

# ── DataFrame ──────────────────────────────────────────────────
df = pd.DataFrame({
    "length":           length,
    "width":            width,
    "height":           height,
    "thickness":        thickness,
    "mass":             mass,
    "material":         material,
    "boundary_cond":    bc,
    "shape":            shape,
    "damping_ratio":    damping,
    "operating_rpm":    rpm,
    "fn1_hz":           fn1,
    "fn2_hz":           fn2,
    "fn3_hz":           fn3,
    "fn4_hz":           fn4,
    "fn1_damped_hz":    fn1_damped,
    "critical_rpm":     critical_rpm,
    "has_resonance":    has_resonance,
    "DAF":              DAF,
})

Path("../data/processed").mkdir(parents=True, exist_ok=True)
df.to_csv("../data/processed/vibration_training_data.csv", index=False)
print(f"✅ Generated {N} vibration training samples")
print(df[["fn1_hz", "fn2_hz", "critical_rpm", "DAF"]].describe())