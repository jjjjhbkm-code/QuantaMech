import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)
N = 10000

# ── Input Features ─────────────────────────────────────────────
stress_max    = np.random.uniform(50, 500, N)      # MPa
stress_min    = np.random.uniform(-200, 200, N)    # MPa (negative = compression)
stress_ratio  = stress_min / stress_max            # R ratio

# Mean and amplitude stress
stress_mean   = (stress_max + stress_min) / 2
stress_amp    = (stress_max - stress_min) / 2

# Material (0=mild steel, 1=alloy steel, 2=aluminum, 3=titanium, 4=cast iron)
material      = np.random.randint(0, 5, N)

# Surface finish (0=polished, 1=ground, 2=machined, 3=as-forged, 4=corroded)
surface       = np.random.randint(0, 5, N)

# Size factor (0=small<10mm, 1=medium 10-50mm, 2=large>50mm)
size_cat      = np.random.randint(0, 3, N)

# Temperature (°C)
temperature   = np.random.uniform(20, 400, N)

# Stress concentration factor (Kt)
kt            = np.random.uniform(1.0, 4.0, N)

# Reliability factor (0=50%, 1=90%, 2=99%, 3=99.9%)
reliability   = np.random.randint(0, 4, N)

# ── Material Properties ────────────────────────────────────────
# Ultimate tensile strength (MPa)
Sut_base = {0: 420, 1: 800, 2: 300, 3: 950, 4: 250}
Sut      = np.array([
    Sut_base[m] * np.random.uniform(0.85, 1.15)
    for m in material
])

# Endurance limit base (Se' = 0.5*Sut for steel)
Se_base  = np.where(
    material <= 1, 0.5 * Sut,           # Steel
    np.where(material == 2, 0.4 * Sut,  # Aluminum
    np.where(material == 3, 0.45 * Sut, # Titanium
    0.35 * Sut))                         # Cast iron
)

# ── Correction Factors (Marin Equation) ───────────────────────
# Surface factor (ka)
ka_vals = {0: 1.0, 1: 0.9, 2: 0.8, 3: 0.65, 4: 0.45}
ka      = np.array([ka_vals[s] * np.random.uniform(0.95, 1.05) for s in surface])

# Size factor (kb)
kb_vals = {0: 1.0, 1: 0.85, 2: 0.70}
kb      = np.array([kb_vals[s] for s in size_cat])

# Temperature factor (kd)
kd      = np.where(temperature <= 70, 1.0,
          np.where(temperature <= 200, 1.0 - 0.001*(temperature-70),
          np.where(temperature <= 350, 0.87 - 0.001*(temperature-200),
          0.72 - 0.001*(temperature-350))))

# Reliability factor (ke)
ke_vals = {0: 1.0, 1: 0.897, 2: 0.814, 3: 0.753}
ke      = np.array([ke_vals[r] for r in reliability])

# Stress concentration factor (kf)
q       = 0.9   # notch sensitivity
kf      = 1 + q * (kt - 1)

# ── Modified Endurance Limit ───────────────────────────────────
Se      = (ka * kb * kd * ke / kf) * Se_base
Se      = np.clip(Se, 20, 500)

# ── Fatigue Life Calculation (Modified Goodman) ───────────────
# σa/Se + σm/Sut = 1/N^b
# Simplified: N = (Se / σa_eff)^(1/b)

# Effective amplitude (Goodman correction)
sigma_a_eff = stress_amp / (1 - stress_mean/Sut)
sigma_a_eff = np.clip(sigma_a_eff, 1, 1000)

# Basquin exponent b (typically -0.05 to -0.15)
b_exp = np.where(material == 2, -0.12,  # Aluminum (steeper)
        np.where(material == 4, -0.10,  # Cast iron
        -0.085))                         # Steel/Titanium

# Fatigue strength coefficient (σf')
sigma_f = Sut * np.random.uniform(1.3, 1.7, N)

# Cycles to failure
N_f = np.where(
    sigma_a_eff <= Se,
    1e9,  # Infinite life below endurance limit
    (sigma_f / sigma_a_eff) ** (1/b_exp)
)
N_f = np.clip(N_f, 1e3, 1e9)
N_f = N_f * np.random.uniform(0.7, 1.3, N)  # scatter

# Safe life (with safety factor 1.25)
N_safe = N_f / 1.25

# Failure probability (%)
fail_prob = np.where(
    N_f >= 1e8, np.random.uniform(0, 5, N),
    np.where(N_f >= 1e6, np.random.uniform(5, 20, N),
    np.where(N_f >= 1e5, np.random.uniform(20, 50, N),
    np.random.uniform(50, 95, N)))
)

# ── DataFrame ──────────────────────────────────────────────────
df = pd.DataFrame({
    "stress_max":       stress_max,
    "stress_min":       stress_min,
    "stress_mean":      stress_mean,
    "stress_amplitude": stress_amp,
    "stress_ratio":     np.clip(stress_ratio, -5, 5),
    "material":         material,
    "surface":          surface,
    "size_category":    size_cat,
    "temperature":      temperature,
    "kt":               kt,
    "reliability":      reliability,
    "Sut":              Sut,
    "Se":               Se,
    "N_failure":        N_f,
    "N_safe":           N_safe,
    "failure_prob_pct": fail_prob,
})

Path("../data/processed").mkdir(parents=True, exist_ok=True)
df.to_csv("../data/processed/fatigue_training_data.csv", index=False)
print(f"✅ Generated {N} fatigue training samples")
print(df[["stress_max", "Se", "N_failure", "failure_prob_pct"]].describe())