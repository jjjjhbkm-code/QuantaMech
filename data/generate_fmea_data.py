import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)
N = 3000

# ── Input Features ───────────────────────────────────────────
max_stress      = np.random.uniform(10, 500, N)      # MPa
safety_factor   = np.random.uniform(0.5, 8, N)
deformation     = np.random.uniform(0, 10, N)        # mm
is_hollow       = np.random.randint(0, 2, N)
hole_count      = np.random.randint(0, 8, N)
thin_walls      = np.random.randint(0, 2, N)
sharp_edges     = np.random.randint(0, 2, N)
temperature     = np.random.uniform(20, 400, N)      # °C
surface_area    = np.random.uniform(100, 50000, N)   # mm²
mass            = np.random.uniform(0.01, 50, N)     # kg
shape_complexity= np.random.randint(0, 4, N)         # 0-3

# ── Failure Mode Labels ───────────────────────────────────────
# 0=fatigue, 1=yielding, 2=buckling, 3=corrosion, 4=fracture

def assign_failure(stress, sf, deform, hollow,
                   holes, thin, sharp, temp):
    if stress > 200 and sf < 2:
        return 4  # fracture
    elif stress > 150 and sharp:
        return 0  # fatigue crack
    elif sf < 1.5:
        return 1  # yielding
    elif hollow and thin:
        return 2  # buckling
    elif temp > 200:
        return 3  # corrosion
    else:
        return 0  # default fatigue

failure_modes = np.array([
    assign_failure(
        max_stress[i], safety_factor[i],
        deformation[i], is_hollow[i],
        hole_count[i], thin_walls[i],
        sharp_edges[i], temperature[i]
    )
    for i in range(N)
])

# ── RPN Components ────────────────────────────────────────────
def compute_severity(stress, sf, mode):
    base = min(10, max(1, int(stress / 50)))
    if mode == 4: base = min(10, base + 2)
    if sf < 1.5:  base = min(10, base + 2)
    return base

def compute_occurrence(stress, sf, holes, sharp):
    base = 5
    if stress > 200: base += 2
    if sf < 2:       base += 2
    if sharp:        base += 1
    if holes > 3:    base += 1
    return min(10, base)

def compute_detection(hollow, thin, complexity):
    base = 4
    if hollow:     base += 2
    if thin:       base += 1
    if complexity > 2: base += 2
    return min(10, base)

severity   = np.array([
    compute_severity(max_stress[i], safety_factor[i], failure_modes[i])
    for i in range(N)
])
occurrence = np.array([
    compute_occurrence(max_stress[i], safety_factor[i],
                      hole_count[i], sharp_edges[i])
    for i in range(N)
])
detection  = np.array([
    compute_detection(is_hollow[i], thin_walls[i], shape_complexity[i])
    for i in range(N)
])
rpn = severity * occurrence * detection

# ── Save ──────────────────────────────────────────────────────
df = pd.DataFrame({
    "max_stress":       max_stress,
    "safety_factor":    safety_factor,
    "deformation":      deformation,
    "is_hollow":        is_hollow,
    "hole_count":       hole_count,
    "thin_walls":       thin_walls,
    "sharp_edges":      sharp_edges,
    "temperature":      temperature,
    "surface_area":     surface_area,
    "mass":             mass,
    "shape_complexity": shape_complexity,
    "failure_mode":     failure_modes,
    "severity":         severity,
    "occurrence":       occurrence,
    "detection":        detection,
    "rpn":              rpn
})

Path("../data/processed").mkdir(parents=True, exist_ok=True)
df.to_csv("../data/processed/fmea_training_data.csv", index=False)
print(f"✅ Generated {N} FMEA training samples")
print(df["failure_mode"].value_counts())