import cocotb
from cocotb.triggers import RisingEdge, Timer
from cocotb.clock import Clock

async def tick(dut, n=1):
    for _ in range(n):
        await RisingEdge(dut.clk)
    await Timer(1, unit = "ns")

@cocotb.test()
async def edge_detector_test(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst.value = 1
    dut.signal_in.value = 0
    await tick(dut)
    dut.rst.value = 0
    await tick(dut)

    dut._log.info("Test 1: Start Pulse")
    dut.signal_in.value = 1
    await tick(dut)

    gelen_start = int(dut.start_pulse.value)
    gelen_stop = int(dut.stop_pulse.value)

    dut._log.info(f"Sinyal 1 oldu -> Start Pulse:{gelen_start}, Stop Pulse :{gelen_stop}")
    assert gelen_start == 1, "Hata! Yükselen kenarda Start Pulse 1 olmadı." 
    assert gelen_stop == 0, "Hata! Düşen kenarda stop_pulse 1 oldu."
    await tick(dut)
    gelen_start = int(dut.start_pulse.value)
    dut._log.info(f"Bir sonraki döngü -> Start pulse: {gelen_start}")
    assert gelen_start == 0, "Hata! Start pulse 1 döngüden fazla sürdü."

    dut._log.info("Test 2: Stop Pulse")
    dut.signal_in.value = 0
    await tick(dut)

    gelen_start = int(dut.start_pulse.value)
    gelen_stop = int(dut.stop_pulse.value)

    dut._log.info(f"Siynal 0 oldu -> Stop pulse: {gelen_stop}, Start pulse: {gelen_start}")
    assert gelen_start == 0 , "Hata! Yükselen kenarda Start Pulse 0 olmadı." 
    assert gelen_stop == 1 , "Hata! Düşen kenarda stop_pulse 1 olmadı."
    await tick(dut)
    gelen_stop = int(dut.stop_pulse.value)
    dut._log.info(f"Bir sonraki döngü -> Stop pulse: {gelen_stop}")
    assert gelen_stop == 0, "Hata! Stop pulse 1 döngüden fazla sürdü."
    dut._log.info("Edge detection testleri başarılı.")