import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)
N = 8000

# ── Input Features ─────────────────────────────────────────────
volume          = np.random.uniform(1000, 1000000, N)    # mm³
surface_area    = np.random.uniform(500, 200000, N)      # mm²
length          = np.random.uniform(10, 500, N)          # mm
width           = np.random.uniform(10, 300, N)          # mm
height          = np.random.uniform(5, 200, N)           # mm
complexity      = np.random.randint(0, 4, N)             # 0=simple 3=complex
hole_count      = np.random.randint(0, 15, N)
thread_count    = np.random.randint(0, 8, N)
surface_count   = np.random.randint(1, 8, N)             # machined surfaces
tolerance_grade = np.random.randint(0, 3, N)             # 0=loose 2=tight
quantity        = np.random.choice([1,5,10,50,100,500], N)

# Machine type (0=lathe, 1=mill3ax, 2=mill5ax, 3=grinder, 4=EDM)
machine         = np.random.randint(0, 5, N)

# Material hardness (HRC)
hardness        = np.random.uniform(15, 65, N)

# Material (0=steel, 1=SS, 2=aluminum, 3=titanium, 4=cast iron)
material        = np.random.randint(0, 5, N)

# ── Machine rates (₹/hr) ──────────────────────────────────────
machine_rates   = {0: 800, 1: 1000, 2: 1800, 3: 1500, 4: 2500}

# ── Time calculations ─────────────────────────────────────────
# Material removal rate factor (harder = slower)
mrr_factor = 1.0 / (1 + hardness/100)

# Setup time (hours)
setup_time = (
    0.5 +
    complexity * 0.4 +
    surface_count * 0.1 +
    np.where(machine >= 2, 0.5, 0) +
    tolerance_grade * 0.2
) * np.random.uniform(0.8, 1.2, N)

# Roughing time (hours)
roughing_time = (
    (volume / 50000) * mrr_factor +
    complexity * 0.3 +
    np.where(machine == 4, volume/30000, 0)
) * np.random.uniform(0.85, 1.15, N)

# Finishing time (hours)
finishing_time = (
    (surface_area / 20000) * (1 + tolerance_grade * 0.5) +
    surface_count * 0.15 +
    complexity * 0.2
) * np.random.uniform(0.85, 1.15, N)

# Drilling time (hours)
drilling_time = (
    hole_count * 0.05 +
    thread_count * 0.1
) * np.random.uniform(0.9, 1.1, N)

# Inspection time (hours)
inspection_time = (
    0.2 +
    complexity * 0.15 +
    tolerance_grade * 0.2 +
    hole_count * 0.02
) * np.random.uniform(0.8, 1.2, N)

# Total cycle time per piece
total_per_piece = (
    setup_time / np.maximum(quantity, 1) +
    roughing_time +
    finishing_time +
    drilling_time +
    inspection_time
)

# Total batch time
total_batch = (
    setup_time +
    (roughing_time + finishing_time +
     drilling_time + inspection_time) * quantity
)

# ── DataFrame ──────────────────────────────────────────────────
df = pd.DataFrame({
    "volume":          volume,
    "surface_area":    surface_area,
    "length":          length,
    "width":           width,
    "height":          height,
    "complexity":      complexity,
    "hole_count":      hole_count,
    "thread_count":    thread_count,
    "surface_count":   surface_count,
    "tolerance_grade": tolerance_grade,
    "quantity":        quantity,
    "machine":         machine,
    "hardness":        hardness,
    "material":        material,
    "setup_time":      np.clip(setup_time,      0.1, 20),
    "roughing_time":   np.clip(roughing_time,   0.1, 50),
    "finishing_time":  np.clip(finishing_time,  0.1, 30),
    "drilling_time":   np.clip(drilling_time,   0,   20),
    "inspection_time": np.clip(inspection_time, 0.1, 10),
    "total_per_piece": np.clip(total_per_piece, 0.2, 100),
    "total_batch":     np.clip(total_batch,     0.5, 5000),
})

Path("../data/processed").mkdir(parents=True, exist_ok=True)
df.to_csv("../data/processed/time_training_data.csv", index=False)
print(f"✅ Generated {N} time estimation training samples")
print(df[[
    "setup_time", "roughing_time",
    "finishing_time", "total_per_piece"
]].describe())