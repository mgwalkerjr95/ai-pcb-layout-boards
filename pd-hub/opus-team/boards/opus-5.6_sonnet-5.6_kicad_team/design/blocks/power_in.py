"""24 V input: jack, fuse, TVS, LM74502 + back-to-back NFETs, bulk; LMR51450 5 V buck. (POWER owner, refs 100-149)"""
from dsl import Sheet

L_PWR = dict(fp="hub_power:L_Sunlord_MWSA0804S", value="4u7", lcsc="C17700167", mpn="MWSA0804S-4R7MT", mfr="Sunlord",
             desc="4.7uH molded, DCR 26.5mOhm max, Isat 11.5A typ, Irms 9.5A typ",
             ds="https://www.lcsc.com/datasheet/C17700167.pdf")
NFET = dict(lcsc="C148250", mpn="BSC028N06NS", mfr="Infineon", desc="60V 2.8mOhm N-MOSFET TDSON-8",
            ds="https://www.infineon.com/dgdl/Infineon-BSC028N06NS-DS-v02_01-EN.pdf")
POLY = dict(fp="Capacitor_SMD:CP_Elec_6.3x7.7", value="100u/35V", lcsc="C454360", mpn="EEHZK1V101XP", mfr="Panasonic",
            desc="100uF 35V hybrid polymer, 6.3x7.7", ds="https://www.lcsc.com/datasheet/C454360.pdf")


def build():
    s = Sheet("power_in", "24 V input protection and 5 V / 5 A buck", paper="A3")

    # ------------------------------------------------------------ input chain
    s.part("J101", "Connector:Barrel_Jack_MountingPin", "Connector_BarrelJack:BarrelJack_CUI_PJ-063AH_Horizontal",
           "PJ-063AH", at=(24, 52), nets={"1": "VJACK", "2": "GND", "MP": "GND"},
           lcsc="C22434582", mpn="PJ-063AH", mfr="Same Sky (CUI)", desc="DC jack 2.0mm pin, 24V 8A, right angle, centre positive",
           ds="https://www.sameskydevices.com/product/resource/pj-063ah.pdf")
    s.part("F101", "Device:Fuse", "Fuse:Fuse_Littelfuse-NANO2-451_453", "10A 125V", at=(44, 50), rot=90,
           nets={"1": "VJACK", "2": "VFUSED"}, lcsc="C44479", mpn="0451010.MRL", mfr="Littelfuse",
           desc="NANO2 very fast acting fuse 10A 125V", ds="https://www.lcsc.com/datasheet/C44479.pdf")
    s.part("D101", "Device:D_TVS", "Diode_SMD:D_SMB", "SMBJ26CA", at=(54, 55), rot=270, mirror=True,
           nets={"1": "VFUSED", "2": "GND"}, lcsc="C83332", mpn="SMBJ26CA", mfr="Littelfuse",
           desc="600W bidirectional TVS, 26V standoff, 28.9V min breakdown, 42.1V clamp @14.3A",
           ds="https://www.lcsc.com/datasheet/C83332.pdf")
    s.r("R104", "100k/1%", a="VFUSED", b="OVSET", at=(66, 66))
    s.r("R105", "4k7/1%", a="OVSET", b="GND", at=(66, 78))
    s.r("R102", "100k/1%", a="VFUSED", b="UVSET", at=(82, 66))
    s.r("R103", "7k5/1%", a="UVSET", b="GND", at=(82, 78))
    s.c("C101", "100n/100V/X7R", a="VFUSED", b="GND", at=(94, 56), pkg="0603")
    s.part("U101", "hub_power:LM74502", "Package_TO_SOT_SMD:TSOT-23-8", "LM74502DDFR", at=(110, 84),
           nets={"5": "VFUSED", "1": "UVSET", "7": "OVSET", "4": "VCAP", "6": "GATE", "8": "QSRC", "2": "GND", "3": "NC"},
           lcsc="C3236215", mpn="LM74502DDFR", mfr="Texas Instruments",
           desc="Reverse polarity and overvoltage protection controller", ds="https://www.ti.com/lit/ds/symlink/lm74502.pdf")
    s.c("C103", "220n/50V/X7R", a="VFUSED", b="VCAP", at=(110, 68), rot=90, pkg="0603")
    s.part("Q101", "hub_power:BSC028N06NS", "Package_TO_SOT_SMD:TDSON-8-1", "BSC028N06NS", at=(130, 50),
           nets={"5": "VFUSED", "1": "QSRC", "2": "QSRC", "3": "QSRC", "4": "GATE"}, **NFET)
    s.part("Q102", "hub_power:BSC028N06NS", "Package_TO_SOT_SMD:TDSON-8-1", "BSC028N06NS", at=(152, 50), mirror=True,
           nets={"5": "+24V", "1": "QSRC", "2": "QSRC", "3": "QSRC", "4": "GATE"}, **NFET)
    s.r("R101", "1k", a="GATE", b="DVDT", at=(138, 84), rot=90)
    s.c("C104", "100n/100V/X7R", a="DVDT", b="GND", at=(144, 87), pkg="0603")
    for ref, x in (("C105", 176), ("C106", 196)):
        s.part(ref, "Device:C_Polarized", at=(x, 55), nets={"1": "+24V", "2": "GND"}, **POLY)
    s.c("C107", "100n/50V/X7R", a="+24V", b="GND", at=(216, 55))

    # VFUSED rail, divider taps, VS
    s.wire((47, 50), (124, 50))
    for x, y in ((54, 52), (66, 63), (82, 63), (94, 53)):
        s.wire((x, 50), (x, y))
    s.wire((98, 50), (98, 80), (100, 80))
    s.wire((98, 68), (107, 68))
    s.wire((113, 68), (123, 68), (123, 80), (120, 80))
    # OV / UVLO nodes
    s.wire((66, 69), (66, 75))
    s.wire((66, 72), (72, 72), (72, 88), (100, 88))
    s.wire((82, 69), (82, 75))
    s.wire((82, 72), (90, 72), (90, 84), (100, 84))
    # gate drive
    s.wire((130, 54), (130, 84))
    s.wire((130, 60), (152, 60), (152, 54))
    s.wire((120, 84), (135, 84))
    s.wire((141, 84), (144, 84))
    # common source
    s.wire((136, 50), (146, 50))
    s.wire((120, 88), (124, 88), (124, 64), (141, 64), (141, 50))
    # +24V rail
    s.wire((158, 50), (216, 50), (216, 52))
    s.wire((176, 50), (176, 52))
    s.wire((196, 50), (196, 52))
    s.box(10, 24, 232, 100, "24 V input: fuse, TVS, reverse polarity + overvoltage cut-off + soft start")
    s.text(12, 30, "J101 centre pin = +24 V (2.0 mm pin, 2.1 mm plug).  F101 10 A: full load 5.3 A = 53 %.\n"
                   "OVP: cuts off above 27.9 V (26.0..29.7 V tol.) so +24V stays below TPS55289 30 V, LMR51450 and LMR33630 36 V.\n"
                   "UVLO: on above 17.8 V, off below 16.3 V.", 1.27)
    s.text(150, 70, "Soft start: C104 sets dV/dt = 60 uA / 100 nF = 0.6 V/ms\n"
                    "(about 40 ms to 24 V, ~0.2 A into ~300 uF).\n"
                    "R101 isolates C104 so turn-off stays fast.\n"
                    "VGS is driven 12-14 V by U101 (FET rating 20 V).", 1.27)

    # ------------------------------------------------------------ 5 V buck
    for ref, x in (("C110", 22), ("C111", 42), ("C112", 62)):
        s.c(ref, "10u/50V/X5R", a="+24V", b="GND", at=(x, 137), pkg="1206")
    s.c("C113", "100n/50V/X7R", a="+24V", b="GND", at=(82, 137))
    s.part("U102", "hub_power:LMR51450", "hub_power:Texas_DRR0012G_WSON-12-1EP_3x3mm", "LMR51450SDRRR", at=(112, 140),
           nets={"10": "+24V", "11": "+24V", "12": "+24V", "9": "EN5", "6": "NC", "5": "NC", "4": "BOOT5",
                 "1": "SW5", "2": "SW5", "3": "SW5", "7": "FB5", "8": "GND", "13": "GND"},
           lcsc="C6890985", mpn="LMR51450SDRRR", mfr="Texas Instruments", desc="36V 5A sync buck, 500kHz (RT open), PFM + spread spectrum",
           ds="https://www.ti.com/lit/ds/symlink/lmr51450.pdf")
    s.r("R106", "100k/1%", a="+24V", b="EN5", at=(72, 156))
    s.r("R107", "7k5/1%", a="EN5", b="GND", at=(72, 166))
    s.c("C108", "100n/50V/X7R", a="BOOT5", b="SW5", at=(130, 130), rot=90)
    s.part("L101", "Device:L", at=(146, 138), rot=90, nets={"1": "SW5", "2": "+5V"}, **L_PWR)
    s.r("R110", "1k", a="+5V", b="FF5", at=(162, 141))
    s.c("C109", "33p/50V/C0G", a="FF5", b="FB5", at=(162, 149))
    s.r("R108", "100k/1%", a="+5V", b="FB5", at=(176, 145))
    s.r("R109", "18k7/1%", a="FB5", b="GND", at=(176, 157))
    for i, x in enumerate((192, 212, 232, 252, 272, 290)):
        s.c(f"C{114 + i}", "22u/25V/X5R", a="+5V", b="GND", at=(x, 141), pkg="0805")
    s.part("C120", "Device:C_Polarized", at=(308, 141), nets={"1": "+5V", "2": "GND"}, **POLY)

    s.wire((16, 134), (104, 134))
    s.wire((104, 138), (96, 138), (96, 161), (72, 161))
    s.wire((72, 159), (72, 163))
    s.wire((120, 134), (124, 134), (124, 130), (127, 130))
    s.wire((133, 130), (136, 130), (136, 138))
    s.wire((120, 138), (143, 138))
    s.wire((149, 138), (308, 138))
    s.wire((120, 144), (126, 144), (126, 152), (176, 152))
    s.wire((176, 148), (176, 154))
    s.wire((176, 138), (176, 142))
    s.box(10, 112, 318, 188, "+5V buck: 5.08 V, 5 A, 500 kHz")
    s.text(192, 156, "VOUT = 0.8 V x (1 + 100k/18.7k) = 5.08 V\n"
                     "EN: on above 17.9 V, off below 14.3 V (starts after the input soft start)\n"
                     "Load: 4.40 A with a 400 mA SD card, 4.98 A with an 800 mA card\n"
                     "(USB-A 3.0, VCONN 0.48..0.66, SD + reader 0.55..0.95, 3V3 0.32, misc 0.05)\n"
                     "C120: bulk for the two VCONN outputs.  L ripple 1.7 Ap-p, peak 5.9 A at 5 A", 1.27)

    s.flag("GND", (272, 30))
    s.flag("VFUSED", (290, 30))
    s.flag("+24V", (272, 44))
    s.flag("+5V", (290, 44))
    s.text(264, 20, "ERC power flags", 1.27)
    return [s]
