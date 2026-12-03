import cocotb
from cocotb.triggers import RisingEdge, Timer
from cocotb.clock import Clock

async def tick(dut, n=1):
    for _ in range(n):
        await RisingEdge(dut.clk)
    await Timer(1, unit = "ns")

@cocotb.test()
async def test_top_modules(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst.value = 1
    dut.ust_esik.value = 120
    dut.alt_esik.value = 80
    await tick(dut)
    dut.rst.value = 0
    await tick(dut)

    test_values = [121, 125, 90, 110, 85, 81, 55, 47, 22]
    for i in test_values:
        dut.signal.value = i
        await tick(dut)
    
    gelen_enerji = int(dut.last_energy.value)
    gelen_valid = int(dut.last_energy_valid.value)
    gelen_time = int(dut.timestamp_out.value)
    dut._log.info(f"Toplam Enerji: {gelen_enerji}, valid: {gelen_valid}, Timestamp: {gelen_time}")
    beklenen = 121+125+90+110+85+81
    assert gelen_enerji == beklenen, "Hata! Enerji yanlış!"
    assert gelen_valid == 1, "Hata! Valid sinyali gelmedi"
    assert gelen_time > 0 , "Hata! Timestamp 0 olamaz"

    dut._log.info("Top modülü başarılı.")

