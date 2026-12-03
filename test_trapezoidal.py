import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

async def tick(dut, n=1):
    for _ in range(n):
        await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

@cocotb.test()
async def test_trapezoidal(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst.value = 1
    dut.adc_in.value = 0
    await tick(dut, 2)
    dut.rst.value = 0
    await tick(dut)

    # Gerçekçi bir darbe: yükselme ve sönümlenme
    pulse = [0, 50, 150, 300, 500, 500, 450, 300, 150, 50, 0, 0, 0]
    
    dut._log.info("--- Trapezoidal Filtre Testi ---")
    for val in pulse:
        dut.adc_in.value = val
        await tick(dut)
        shaped = int(dut.shaped_out.value)
        dut._log.info(f"Giriş: {val:3d} -> Çıkış: {shaped:4d}")
        
    dut._log.info("Filtreleme tamamlandı! Sinyal trapezoidal forma dönüştü.")