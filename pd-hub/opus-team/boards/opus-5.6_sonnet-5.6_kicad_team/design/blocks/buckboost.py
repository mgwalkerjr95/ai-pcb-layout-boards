"""TPS55289 buck-boost, two instances: buckboost1 (refs 3xx, I2C 0x74) and buckboost2 (refs 4xx, 0x75). (POWER owner)"""
from dsl import Sheet
from power_in import L_PWR


def make(n):
    base = 300 if n == 1 else 400
    addr = "0x74" if n == 1 else "0x75"
    s = Sheet(f"buckboost{n}", f"TPS55289 buck-boost {n}: VPD{n}, I2C {addr}", paper="A3")
    R = lambda i: f"R{base + i}"
    C = lambda i: f"C{base + i}"
    vcc = f"VCC{n}"
    vout, vpd = "VOUT", f"VPD{n}"

    # IC centre at (140, 80): left/right pins at x = 126 / 154, top pins at y = 66
    s.part(f"U{base + 1}", "hub_power:TPS55289", "hub_power:Texas_RYQ0021A_VQFN-HR-21_3x5mm", "TPS55289RYQR", at=(140, 80),
           nets={"7": "+24V", "18": vcc, "21": "GND", "1": "BB_EN", "2": vcc if n == 1 else "GND",
                 "3": "I2C1_SCL", "4": "I2C1_SDA", "5": "DITH", "6": "FSW",
                 "11": vout, "12": vout, "13": vpd, "14": "BB_INT_N", "15": "COMP", "16": "NC",
                 "20": "BOOT1", "8": "SW1", "10": "SW2", "19": "BOOT2", "17": "GND", "9": "GND"},
           lcsc="C5942077", mpn="TPS55289RYQR", mfr="Texas Instruments", desc="30V 8A buck-boost with I2C, VQFN-HR-21",
           ds="https://www.ti.com/lit/ds/symlink/tps55289.pdf")

    # ---- power stage: inductor and bootstrap capacitors
    s.part(f"L{base + 1}", "Device:L", at=(140, 40), rot=90, nets={"1": "SW1", "2": "SW2"}, **L_PWR)
    s.c(C(1), "100n/50V/X7R", a="BOOT1", b="SW1", at=(127, 54), rot=90)
    s.c(C(2), "100n/50V/X7R", a="SW2", b="BOOT2", at=(153, 54), rot=90)
    s.wire((138, 66), (138, 46), (134, 46), (134, 40), (137, 40))
    s.wire((142, 66), (142, 46), (146, 46), (146, 40), (143, 40))
    s.wire((134, 66), (134, 60), (124, 60), (124, 54))
    s.wire((130, 54), (138, 54))
    s.wire((146, 66), (146, 60), (156, 60), (156, 54))
    s.wire((142, 54), (150, 54))

    # ---- input capacitors
    for i, x in enumerate((22, 41, 60, 79)):
        s.c(C(3 + i), "10u/50V/X5R", a="+24V", b="GND", at=(x, 75), pkg="1206")
    s.c(C(7), "100n/50V/X7R", a="+24V", b="GND", at=(99, 75))
    s.wire((18, 72), (126, 72))

    # ---- output capacitors, shunt
    for i, x in enumerate((170, 190, 210, 230)):
        s.c(C(8 + i), "22u/25V/X5R", a=vout, b="GND", at=(x, 75), pkg="1206")
    s.c(C(12), "100n/50V/X7R", a=vout, b="GND", at=(250, 75))
    s.part(C(13), "Device:C_Polarized", "Capacitor_SMD:CP_Elec_6.3x7.7", "100u/35V", at=(268, 75),
           nets={"1": vout, "2": "GND"}, lcsc="C454360", mpn="EEHZK1V101XP", mfr="Panasonic",
           desc="100uF 35V hybrid polymer, 6.3x7.7", ds="https://www.lcsc.com/datasheet/C454360.pdf")
    s.r(R(2), "10m/1%", a=vout, b=vpd, at=(286, 72), rot=90, pkg="1206",
        lcsc="C723412", mpn="PA1206FRE470R01Z", mfr="YAGEO", desc="10mOhm 1% 1W current sense 1206")
    s.c(C(14), "1n/50V/X7R", a=vout, b=vpd, at=(286, 64), rot=90)
    s.c(C(19), "22u/25V/X5R", a=vpd, b="GND", at=(304, 75), pkg="1206")   # on VPD itself, behind the shunt
    s.wire((154, 72), (283, 72))
    s.wire((154, 76), (158, 76), (158, 72))
    s.wire((283, 64), (280, 64), (280, 72))
    s.wire((289, 64), (292, 64), (292, 72))
    s.wire((289, 72), (304, 72))

    # ---- compensation, FSW, dither
    s.r(R(3), "47k", a="COMP", b="COMPZ", at=(162, 95))
    s.c(C(15), "4n7/50V/X7R", a="COMPZ", b="GND", at=(162, 104))
    s.c(C(16), "33p/50V/C0G", a="COMP", b="GND", at=(184, 97))
    s.wire((154, 88), (184, 88), (184, 94))
    s.wire((162, 88), (162, 92))
    s.wire((162, 98), (162, 101))
    s.r(R(4), "49k9/1%", a="FSW", b="GND", at=(116, 101))
    s.c(C(17), "10n/50V/X7R", a="DITH", b="GND", at=(98, 101))
    s.wire((126, 94), (116, 94), (116, 98))
    s.wire((126, 92), (98, 92), (98, 98))

    # ---- VCC from +5V; one common EN pull-down, on buckboost1 only
    s.r(R(1), "1R", a="+5V", b=vcc, at=(36, 130), rot=90)
    s.c(C(18), "10u/25V/X5R", a=vcc, b="GND", at=(48, 133), pkg="0603")
    s.wire((39, 130), (48, 130))
    if n == 1:
        s.r(R(5), "100k", a="BB_EN", b="GND", at=(84, 133))

    s.box(12, 60, 114, 86, "Input: 24 V")
    s.box(167, 56, 318, 86, f"Output and 10 mOhm current-sense shunt -> VPD{n}")
    s.box(18, 116, 108, 144, "VCC from +5V (EXTVCC = GND)" + (", BB_EN pull-down" if n == 1 else ""))
    s.text(198, 100, "Compensation: RC 47k, CC 4.7n, CP 33p -> crossover about 10 kHz\n"
                     "with ~150 uF effective output capacitance (DS eq. 24-26).\n"
                     "FSW 49.9k = 400 kHz.  C on DITH/SYNC: +/-7 % spread, ~700 Hz.", 1.27)
    en = "BB_EN (common to both converters) has its 100k pull-down" + ("" if n == 1 else " on buckboost1")
    s.text(20, 150, f"I2C address {addr} (MODE {'to VCC = high' if n == 1 else 'to GND = low'}).  {en}; outputs also stay off until OE = 1.\n"
                    "Firmware: keep internal feedback (REG 04h FB = 0, INTFB = 11, 10 mV/step); set IOUT_LIMIT per contract (10 mOhm:\n"
                    "V_ISP-ISN = I x 10 mOhm, default 50 mV = 5 A); REG 06h: OE, HICCUP, FPWM = 1, DISCHG as needed.\n"
                    "FB/INT is the open-drain fault output, wired-OR on BB_INT_N (pull-up on the MCU sheet).  CDC open.\n"
                    "24 V -> 5/9/15/20 V is always buck mode: L ripple <= 3.2 Ap-p, peak <= 4.6 A at 3 A.", 1.27)
    return s


def build():
    return [make(1), make(2)]
