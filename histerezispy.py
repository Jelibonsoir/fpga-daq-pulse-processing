"""

import cocotb
from cocotb.triggers import RisingEdge, Timer
from cocotb.clock import Clock

async def tick(dut, n=1):
    for _ in range(n):
        await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

@cocotb.test()
async def threshold_val(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    # Reset
    dut.rst.value = 1
    dut.ust_esik.value = 120
    dut.alt_esik.value = 80
    
    await tick(dut)
    dut.rst.value = 0
    await tick(dut)

    dut._log.info("Test 1: Alt bölgeden Yukarı Çıkış.")

    for val in [50, 90, 110, 130]:
        dut.a.value = val
        await tick(dut)
        gelen = int(dut.c.value)
        dut._log.info(f"Sinyal: {val}, Gelen: {gelen}")
    
    assert int(dut.c.value) == 1, "Hata! 130 değeri üst eşiği (120) geçti ama çıkış 1 olmadı.!"
    dut._log.info("-> Çıkış 1 oldu (Doğru)")

    dut._log.info("Test 2: Üst bölgeden Aşağı Düşüş.")
    for val in [110, 100, 90, 70]:
        dut.a.value = val
        await tick(dut)
        gelen = int(dut.c.value)
        dut._log.info(f"Sinyal: {val}, Gelen: {gelen}")
    assert int(dut.c.value) == 0, "Hata! 70 değeri alt eşiğin (80) altına düştü ama çıkış 0 olmadı."
    dut._log.info("-> Çıkış 0 oldu (Doğru)")

    dut._log.info("Test 3: Aradaki bölge")
    dut.a.value = 130
    await tick(dut)
    assert int(dut.c.value) == 1, "Hata! Çıkış 1 olmalıydı."

    dut.a.value = 100
    await tick(dut)
    gelen = int(dut.c.value)
    dut._log.info(f"Sinyal: 100, Gelen: {gelen}")
    assert gelen == 1, "Hata! ara bölgede çıkış eski durumunu korumalıyıd."

    dut.a.value = 81
    await tick(dut)
    gelen = int(dut.c.value)
    dut._log.info(f"Sinyal: 81, Gelen: {gelen}")
    assert gelen == 1, "Hata! 81 değeri alt eşiğin (80) üstünde ama çıkış 1 olmadı."
    
    dut._log.info("Histerezis testi tamalandı. Testler Başarılı.")
    """

import cocotb
from cocotb.triggers import RisingEdge, Timer
from cocotb.clock import Clock

async def tick(dut, n=1):
    for _ in range(n):
        await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

@cocotb.test()
async def threshold_val(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst.value = 1
    dut.ust_esik.value = 120
    dut.alt_esik.value = 80

    await tick(dut)

    dut.rst.value = 0

    dut._log.info("Alttan üste")
    for val in [50, 90, 110, 130]:
        dut.a.value = val
        await tick(dut)
        gelen = int(dut.c.value)
        dut._log.info(f"Sinyal : {val}, gelen: {gelen}")
    assert gelen == 1 , "Hata! Değer 130 eşik değeri geçti ama çıkış 1 olmadı."
    dut._log.info("-> Çıkış 1 oldu.")

    dut._log.info("Üstten alta")
    for val in [120, 110, 90, 70]:
        dut.a.value = val
        await tick(dut)
        gelen = int(dut.c.value)
        dut._log.info(f"Sinyal: {val}, gelen = {gelen}")
    assert gelen == 0, "Hata! Değer 70 eşik değerin altında ama çıkış 1 olmadı."
    dut._log.info("-> Çıkış 0 oldu.")

    dut._log.info("Ara bölge")
    dut.a.value = 130
    await tick(dut)
    for val in [118, 106, 92, 81]:
        dut.a.value = val
        await tick(dut)
        gelen = int(dut.c.value)
        dut._log.info(f"Sinyal: {val}, gelen = {gelen}")
        assert gelen == 1, "Hata! Değerler ölü bölgede çıktı 1'de kalmalıydı."
    