import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from test_top_modules import row_to_adc_waveform

# 1. Load simulation results and raw waveform parameters
res_df = pd.read_csv("fpga_sim_results.csv")
raw_df = pd.read_csv("Data/waveform_labels.csv")

# Filter valid triggered events (triggered == 1)
valid = res_df[res_df["triggered"] == 1].copy()

# Perform linear regression: y = m*x + b
m, b = np.polyfit(valid["edep_nai_keV"], valid["fpga_integral"], 1)
fit_line = m * valid["edep_nai_keV"] + b

# Calculate coefficient of determination (R^2)
ss_res = np.sum((valid["fpga_integral"] - fit_line) ** 2)
ss_tot = np.sum((valid["fpga_integral"] - valid["fpga_integral"].mean()) ** 2)
r2 = 1 - (ss_res / ss_tot)

# --- PLOT 1: ENERGY CALIBRATION AND LINEARITY ---
plt.figure(figsize=(9, 5))
plt.scatter(
    valid["edep_nai_keV"],
    valid["fpga_integral"],
    alpha=0.6,
    s=20,
    color="blue",
    label=f"FPGA Measurements ({len(valid)} Events)",
)

# Plot sorted linear regression line
x_sorted = np.sort(valid["edep_nai_keV"])
plt.plot(
    x_sorted,
    m * x_sorted + b,
    color="red",
    linewidth=2,
    label=f"Linear Fit: y = {m:.1f}x + {b:.0f} (R² = {r2:.4f})",
)

plt.title("Geant4 True Energy vs. FPGA Integrator Output")
plt.xlabel("Geant4 Deposited Energy - edep_nai_keV (keV)")
plt.ylabel("FPGA Integrator Sum (ADC Counts)")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig("calibration.png")
plt.close()

# --- PLOT 2: HYSTERESIS TRIGGERING & INTEGRATION WINDOW ON A SINGLE PULSE ---
# Select a sample 59.5 keV event
sample_row = raw_df[raw_df["edep_nai_keV"] == 59.5].iloc[0]
adc_wave = row_to_adc_waveform(sample_row)
t_ns = np.arange(len(adc_wave)) * float(sample_row["dt_ns"])

high_threshold = 202
low_threshold = 182

plt.figure(figsize=(10, 4.5))
plt.plot(
    t_ns, adc_wave, color="navy", linewidth=1.2, label="10-Bit ADC Waveform"
)
plt.axhline(
    high_threshold,
    color="green",
    linestyle="--",
    label=f"High Threshold ({high_threshold}) -> start_pulse",
)
plt.axhline(
    low_threshold,
    color="orange",
    linestyle="--",
    label=f"Low Threshold ({low_threshold}) -> stop_pulse",
)

# Shade the active integration region
active_mask = adc_wave >= low_threshold
plt.fill_between(
    t_ns,
    low_threshold,
    adc_wave,
    where=active_mask,
    color="green",
    alpha=0.35,
    label="Integrator Active Window",
)

plt.title(
    f"Sample Scintillation Pulse ({sample_row['edep_nai_keV']} keV) and FPGA Trigger Window"
)
plt.xlabel("Time (ns)")
plt.ylabel("ADC Code (0 - 1023)")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig("pulse and trigger.png", dpi=150)
plt.close()