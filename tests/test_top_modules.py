import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
import numpy as np
import pandas as pd


def row_to_adc_waveform(row, adc_bits=10):
  """
  Generates a bi-exponential ADC waveform based on Geant4 simulation parameters. 
  """
  
  adc_max = (2**adc_bits) - 1  # 1023

  n_samples = int(row["n_samples"])
  dt_ns = float(row["dt_ns"])
  t0_ns = float(row["t0_ns"])
  tau_r = float(row["tau_rise_ns"])
  tau_d = float(row["tau_decay_ns"])
    
  t = np.arange(n_samples) * dt_ns
  pulse = np.zeros_like(t)
  mask = t >= t0_ns
  t_shifted = t[mask] - t0_ns

  raw_pulse = np.exp(-t_shifted / tau_d) - np.exp(-t_shifted / tau_r)
  if np.max(raw_pulse) > 0:
    pulse[mask] = raw_pulse / np.max(raw_pulse)

  baseline = row["baseline_fraction"] * adc_max
  amplitude = row["true_amplitude_norm"] * adc_max
  noise_sigma = row["noise_sigma_fraction"] * adc_max

  noise = np.random.normal(0, noise_sigma, size=n_samples)
  signal = baseline + (amplitude * pulse) + noise

  return np.clip(np.round(signal), 0, adc_max).astype(int)


async def tick(dut, n=1):
  for _ in range(n):
    await RisingEdge(dut.clk)
  await Timer(1, unit="ns")


@cocotb.test()
async def test_randomized_physics_events(dut):
  np.random.seed(42)

  df = pd.read_csv("waveform_labels.csv")

  unique_df = (
      df.dropna(subset=["edep_nai_keV"])
      .drop_duplicates(subset=["edep_nai_keV"])
      .sample(frac=1, random_state=42)
      .reset_index(drop=True)
  )

  dut._log.info(
      f"Toplam {len(unique_df)} benzersiz enerji olayı rastgele sırayla simüle"
      " edilecek."
  )

  dt_ns = int(unique_df["dt_ns"].iloc[0])
  cocotb.start_soon(Clock(dut.clk, dt_ns, unit="ns").start())

  # Başlangıç ve Reset
  baseline_adc = int(round(unique_df["baseline_fraction"].iloc[0] * 1023))
  dut.rst.value = 1
  dut.signal_in.value = baseline_adc
  dut.upper_threshold.value = baseline_adc + 35  # 137
  dut.lower_threshold.value = baseline_adc + 15  # 117

  await tick(dut, 10)
  dut.rst.value = 0
  await tick(dut, 5)

  results = []
  trigger_sequence = [] 

  for idx, row in unique_df.iterrows():
    adc_wave = row_to_adc_waveform(row, adc_bits=10)
    detected_energy = None
    detected_ts = None

    # Darbeyi FPGA'ya sür
    for sample in adc_wave:
      dut.signal_in.value = int(sample)
      await tick(dut, 1)

      if int(dut.last_energy_valid.value) == 1:
        detected_energy = int(dut.last_energy.value)
        detected_ts = int(dut.timestamp_out.value)

    triggered = 1 if detected_energy is not None else 0
    trigger_sequence.append(triggered)

    kev = row["edep_nai_keV"]
    results.append({
        "sim_order": idx,
        "geant4_event_id": int(row["geant4_event_id"]),
        "edep_nai_keV": kev,
        "triggered": triggered,
        "fpga_integral": detected_energy,
        "timestamp": detected_ts,
    })

    idle_cycles = int(np.random.randint(5, 60))
    for _ in range(idle_cycles):
      idle_sample = int(np.clip(round(np.random.normal(baseline_adc, 3)), 0, 1023))
      dut.signal_in.value = idle_sample
      await tick(dut, 1)

  res_df = pd.DataFrame(results)
  res_df.to_csv("fpga_sim_results.csv", index=False)

  seq_preview = "".join(map(str, trigger_sequence[:30]))
  dut._log.info(f"Trigger series of first third events (1/0): {seq_preview}...")
  dut._log.info(
      f"Sum value of Triggers: {sum(trigger_sequence)} / {len(trigger_sequence)}"
  )
