# FPGA-Based Pulse Processing Chain for DAQ

This repository contains a self-directed FPGA/DAQ project implementing a real-time pulse-processing chain in SystemVerilog. The design is intended for detector readout applications in particle physics.

## System Architecture
The processing chain consists of the following modules:
1. **Hysteresis Threshold (Schmitt Trigger):** Eliminates noise around the threshold level.
2. **Edge Detector:** Identifies the rising and falling edges of valid pulses (start/stop).
3. **Integrator:** Accumulates the pulse energy (ADC counts) between start and stop signals.
4. **Timestamp:** Records the absolute time (in clock cycles) of the event.

## Verification
The design is thoroughly verified using cocotb and Icarus Verilog. The testbenches include:
1. Synthetic Tests: Basic unit tests for each module (hysteresis, edge detection, integrator) using hand-crafted pulses.
2.Physics-Informed Tests: Integration tests using Geant4-simulated waveforms (waveform_labels.csv). The testbench reads the physical parameters (tau_rise, tau_decay, true_amplitude_norm) and generates realistic bi-exponential ADC pulses. It then feeds them to the FPGA and validates the extracted energy and timestamp against the true Geant4 values.
3.Results: The system achieved a trigger efficiency of >99% with a low threshold, and successfully demonstrated the trade-off between efficiency and noise rejection by adjusting the hysteresis thresholds.

## Analysis & Calibration
1. Data/calibration.png: A linear fit plot showing the FPGA integrator output (ADC counts) vs. true Geant4 energy (keV). The excellent linearity (R^2 > 0.99) confirms the accuracy of the energy extraction.
2. Data/pulse and trigger.png: A visualization of a single pulse with the active integration window and hysteresis thresholds.

## How to Run
1. Clone the repository.
2. Ensure `iverilog`, `cocotb`, and `gtkwave` are installed.
3. Run `make` to execute the testbench.

## Repository Structure
1. src/: SystemVerilog source files
2. tests/: cocotb Python testbenches and analysis scripts
3. Data/: Geant4 simulation data (.csv) and generated calibration plots
4. Makefile: Simulation and build configuration 

## Future Work
1. Implement a full Trapezoidal Filter with configurable rise and flat-top times.
2. Add a FIFO buffer for high-rate data transmission.
