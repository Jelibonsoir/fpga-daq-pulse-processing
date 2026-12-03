"""

import cocotb
import csv
import random
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

async def tick(dut, n=1):
    for _ in range(n):
        await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

def generate_pulse_from_energy(energy_keV, num_samples=50):  # 50 örneğe çıkardık
    # Kalibrasyon: 1 keV = 10 ADC count (biraz daha büyük yapalım)
    peak_adc = int(energy_keV * 10)
    if peak_adc > 1023: 
        peak_adc = 1023
    
    pulse = []
    for i in range(num_samples):
        if i < 10:  # Yükselme süresini uzattık (10 örnek)
            val = peak_adc * (i / 10)
        else:       # Sönümlenme
            val = peak_adc * (1 - (i - 10) / (num_samples - 10))
        
        val = max(0, int(val + random.randint(-3, 3)))
        pulse.append(val)
    return pulse

@cocotb.test()
async def test_geant4_data(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    
    # Reset
    dut.rst.value = 1
    dut.signal.value = 0
    dut.ust_esik.value = 50   # Eşiği düşürdük
    dut.alt_esik.value = 20   # Alt eşiği düşürdük
    await tick(dut, 2)
    dut.rst.value = 0
    await tick(dut)
    
    # CSV dosyasını oku
    with open('waveform_labels.csv', mode='r') as file:
        okuyucu = csv.DictReader(file)
        satirlar = list(okuyucu)
        
        # Tekrarlanabilirlik için seed
        random.seed(1)
        secilenler = random.sample(satirlar, 100)
        
        basarili = 0
        basarisiz = 0
        
        for i, satir in enumerate(secilenler):
            edep = float(satir['edep_nai_keV'])
            event_class = satir['event_class']
            
            # Enerji 0 ise atla (zero olaylar)
            if edep < 1.0:
                continue
            
            pulse = generate_pulse_from_energy(edep)
            
            for val in pulse:
                dut.signal.value = val
                await tick(dut)
            
            # Darbenin bitmesini bekle (daha uzun süre)
            await tick(dut, 6)
            gelen_valid = int(dut.last_energy_valid.value)
            gelen_enerji = int(dut.last_energy.value)
            
            if gelen_valid == 1:
                basarili += 1
                if i % 10 == 0:
                    dut._log.info(f"Olay {i}: {event_class}, Enerji: {edep:.1f} keV, Toplanan: {gelen_enerji}")
            else:
                basarisiz += 1
                if i < 5: # İlk 5 hatayı göster
                    dut._log.error(f"HATA! Olay {i}: {event_class}, Enerji: {edep} keV, valid gelmedi!")

    dut._log.info(f"Test tamamlandı. Başarılı: {basarili}, Başarısız: {basarisiz}")
    assert basarili > 0, "Hiçbir olay işlenemedi!"
    dut._log.info("Gerçek Geant4 Verisiyle Test Başarılı! ✅")

"""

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
  dut.signal.value = baseline_adc
  dut.ust_esik.value = baseline_adc + 35  # 137
  dut.alt_esik.value = baseline_adc + 15  # 117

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
      dut.signal.value = int(sample)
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
      dut.signal.value = idle_sample
      await tick(dut, 1)

  res_df = pd.DataFrame(results)
  res_df.to_csv("fpga_sim_results.csv", index=False)

  seq_preview = "".join(map(str, trigger_sequence[:30]))
  dut._log.info(f"İlk 30 olayın tetiklenme dizisi (1/0): {seq_preview}...")
  dut._log.info(
      f"Toplam Tetiklenen: {sum(trigger_sequence)} / {len(trigger_sequence)}"
  )
