"""
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

@cocotb.test()
async def threshold_val(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    dut.rst.value = 1
    dut.a.value = 0
    dut.esik.value = 100

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)

    dut.rst.value = 0
    await RisingEdge(dut.clk)

    test_values = [50, 90, 100, 101, 150, 99, 0]
    for val in test_values:
        dut.a.value = val
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

        gelen = int(dut.c.value)
        beklenen = 1 if val >= 100 else 0
        dut._log.info(f"Sinyal: {val}, Beklenen: {beklenen}, Gelen: {gelen}")
        assert gelen == beklenen, f"Hata! Beklenen: {beklenen}, Gelen: {gelen}"
    dut._log.info("Tüm testler başarıyla tamamlandı.")

"""

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
import random

async def tick(dut, n=1):
    for _ in range(n):
        await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

@cocotb.test()
async def threshold_val(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    # Reset
    dut.rst.value = 1
    dut.esik.value = 100
    await tick(dut)
    dut.rst.value = 0
    await tick(dut)

    # 20 tane rastgele değer üret
    test_degerleri = random.sample(range(0, 200), 20)

    for val in test_degerleri:
        dut.a.value = val
        
        if val < 100:
            # DURUM 1: Eşiği geçemeyenler
            await tick(dut)
            gelen = int(dut.c.value)
            assert gelen == 0, f"Hata! {val} eşiği geçemedi ama çıkış {gelen}."
            dut._log.info(f"[Eşik Altı] Sinyal: {val} -> Çıkış: {gelen} (Doğru)")
            
        else:
            # DURUM 2 ve 3: Eşiği geçenler. 
            # Bu sinyalin eşiğin üzerinde kaç döngü kalacağını rastgele belirleyelim (1 ile 8 arası)
            kalis_suresi = random.randint(1, 8)
            dut._log.info(f"[Eşik Üstü] Sinyal: {val}, Eşikte Kalma Süresi: {kalis_suresi} döngü")
            
            for i in range(kalis_suresi):
                await tick(dut)
                gelen = int(dut.c.value)
                
                # Donanımımız (senin .sv kodun) tam olarak 5. döngü bittikten sonra (yani 6. vuruşta) 1 yapıyor.
                if i < 5:
                    assert gelen == 0, f"Hata! Erken tetikleme. Sinyal: {val}, Döngü: {i+1}"
                else:
                    # Eğer sinyal 5 döngüden fazla kaldıysa, artık çıkış 1 olmalı
                    assert gelen == 1, f"Hata! Sinyal 5 döngüyü geçti ama tetiklenmedi. Döngü: {i+1}"
            
            # Eğer sinyal 5 döngüden kısa kaldıysa, çıkış hala 0 olmalı!
            if kalis_suresi <= 5:
                gelen = int(dut.c.value)
                assert gelen == 0, f"Hata! Gürültü elenmedi. Sinyal: {val}, Çıkış: {gelen}"
                dut._log.info(f"  -> Gürültü (Spike) Başarıyla Elendi! Çıkış: 0")
            else:
                gelen = int(dut.c.value)
                assert gelen == 1, f"Hata! Gerçek sinyal tetiklenmedi. Sinyal: {val}, Çıkış: {gelen}"
                dut._log.info(f"  -> Gerçek Sinyal Tetiklendi! Çıkış: 1")

        # Bir sonraki test değerine geçmeden önce sinyali sıfırla
        dut.a.value = 0
        await tick(dut, 2) # Sayacın ve çıkışın sıfırlanması için 2 döngü bekle

    dut._log.info("Tüm testler (Gürültü ve Gerçek Sinyal) başarıyla tamamlandı.")

