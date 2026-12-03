# FPGA-Based Pulse Processing Chain for DAQ

This repository contains a self-directed FPGA/DAQ project implementing a real-time pulse-processing chain in SystemVerilog. The design is intended for detector readout applications in particle physics.

## System Architecture
The processing chain consists of the following modules:
1. **Hysteresis Threshold (Schmitt Trigger):** Eliminates noise around the threshold level.
2. **Edge Detector:** Identifies the rising and falling edges of valid pulses (start/stop).
3. **Integrator:** Accumulates the pulse energy (ADC counts) between start and stop signals.
4. **Timestamp:** Records the absolute time (in clock cycles) of the event.

## Verification
The design is verified using **cocotb** and **Icarus Verilog**. The testbench applies synthetic and ADC-quantised pulse waveforms, checking the energy extraction and timestamp accuracy against Python reference models.

## How to Run
1. Clone the repository.
2. Ensure `iverilog`, `cocotb`, and `gtkwave` are installed.
3. Run `make` to execute the testbench.

## Future Work
- Upgrade the integrator to a full **Trapezoidal Filter** for improved energy resolution.
- Test with Geant4-simulated waveforms.
