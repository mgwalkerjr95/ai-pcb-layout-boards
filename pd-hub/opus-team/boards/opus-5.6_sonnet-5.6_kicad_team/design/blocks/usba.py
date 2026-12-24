"""Two USB 3.0 Type-A ports (CDP) on hub 2 ports 1 and 2: current-limited VBUS, current sense, ESD (data agent)."""
from dsl import Sheet, EXTRA_GLOBALS

EXTRA_GLOBALS.update(f"{s}_{p}" for s in ("H2P1_TX", "H2P1_RX", "A1_D", "H2P2_TX", "H2P2_RX", "A2_D") for p in "PN")

C100N = "100n/16V/X7R"
ESD = dict(lcsc="C138714", mpn="TPD4E05U06DQAR", mfr="Texas Instruments", desc="4-channel ESD array, 0.5 pF, flow-through",
           ds="https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf")


def port(s, k, y0):
    b = 1100 + 10 * (k - 1)                # port 1: 1101.., port 2: 1111..
    R = lambda i: f"R{b + i}"
    C = lambda i: f"C{b + i}"
    a, fault, vbus, vin = f"A{k}_", f"USBA{k}_FAULT_N", f"VBUS_A{k}", f"A{k}_IN"
    s.box(14, y0, 308, y0 + 90, f"USB-A {k} (hub 2 port {k}, CDP): 1.55 A minimum current limit")

    # ---- VBUS: shunt, switch, bulk
    y = y0 + 24
    s.r(R(1), "30m 1% 0.5W", "+5V", vin, at=(36, y), rot=90, pkg="0805", lcsc="C858599", mpn="PE0805FRF470R03L",
        mfr="Yageo", desc="30 mOhm current sense: 1.5 V/A at the INA output")
    s.part(f"U{1100 + k}", "hub_data:TPS2557DRB", "Package_DFN_QFN:Texas_DRB0008A", "TPS2557", at=(100, y0 + 30),
           nets={"2": vin, "3": vin, "4": fault, "5": a + "ILIM", "6": vbus, "7": vbus, "8": fault, "1": "GND", "9": "GND"},
           lcsc="C130056", mpn="TPS2557DRBR", mfr="Texas Instruments", desc="5 V power switch, adjustable current limit",
           ds="https://www.ti.com/lit/ds/symlink/tps2557.pdf")
    s.flag(vin, (24, y0 + 40))
    s.wire((39, y), (46, y))
    s.wire((46, y), (66, y))
    s.wire((66, y), (88, y))
    s.wire((88, y), (90, y))
    s.wire((88, y), (88, y + 2), (90, y + 2))
    s.c(C(1), "10u/10V/X5R", vin, "GND", at=(46, y + 8), pkg="0603")
    s.c(C(2), C100N, vin, "GND", at=(66, y + 8))
    s.wire((46, y), (46, y + 5))
    s.wire((66, y), (66, y + 5))
    s.r(R(2), "61.9k/0.1%", a + "ILIM", "GND", at=(84, y0 + 42), lcsc="C2686415", mpn="ARG02BTC6192", mfr="Viking Tech",
        desc="ILIM: 1.59 / 1.79 / 1.96 A min/typ/max")
    s.wire((90, y0 + 32), (84, y0 + 32), (84, y0 + 39))
    s.wire((110, y), (112, y))
    s.wire((110, y + 2), (112, y + 2), (112, y))
    s.wire((112, y), (134, y))
    s.wire((134, y), (152, y))
    s.wire((152, y), (170, y))
    s.wire((170, y), (182, y))
    s.part(f"C{b + 3}", "Device:C_Polarized", "Capacitor_SMD:CP_Elec_6.3x5.8", "150u/10V", at=(134, y + 8),
           nets={"1": vbus, "2": "GND"}, lcsc="C48970647", mpn="RYHV10V150UF6*5", mfr="Honor Elec",
           desc="Polymer aluminium, 150 uF 10 V, 6.3 x 5.8 mm")
    s.c(C(4), C100N, vbus, "GND", at=(152, y + 8))
    s.r(R(3), "1k", vbus, "GND", at=(170, y + 8))
    for x in (134, 152, 170):
        s.wire((x, y), (x, y + 5))
    s.text(92, y0 + 46, "EN and FAULT both sit on the hub's PRT_CTL pin\n(no external pull-up): high = port on,\n"
                        "low = port off or over-current.", size=1.0)

    for x in (100, 102):
        s.wire((x, y0 + 36), (x, y0 + 38))
    s.wire((100, y0 + 38), (102, y0 + 38))

    # ---- current sense
    y = y0 + 68
    s.part("U1103", "Amplifier_Current:INA2180AxxDGK", "Package_SO:VSSOP-8_3x3mm_P0.65mm", "INA2180A2", at=(58, y),
           nets=({"3": "+5V", "2": vin, "1": a + "ISNS"} if k == 1 else {"5": "+5V", "6": vin, "7": a + "ISNS"}),
           unit=k, lcsc="C2058508", mpn="INA2180A2IDGKR", mfr="Texas Instruments", desc="Dual current-sense amplifier, 50 V/V",
           ds="https://www.ti.com/lit/ds/symlink/ina2180.pdf")
    s.r(R(4), "1k", a + "ISNS", f"USBA{k}_IMON", at=(78, y), rot=90)
    s.c(C(5), C100N, f"USBA{k}_IMON", "GND", at=(90, y + 6))
    s.wire((81, y), (90, y))
    s.wire((90, y), (102, y))
    s.wire((90, y), (90, y + 3))
    s.text(20, y0 + 82, "IMON = I x 30 mOhm x 50 = 1.5 V/A (2.94 V at the 1.96 A maximum limit, 15 mV at 10 mA).", size=1.0)

    # ---- AC coupling
    for i, (ref, pol) in enumerate(((C(6), "P"), (C(7), "N"))):
        s.c(ref, C100N, f"H2P{k}_TX_{pol}", f"{a}TX_{pol}", at=(206, y0 + 16 + 10 * i), rot=90)
    for i, (cref, rref, pol) in enumerate(((C(8), R(5), "P"), (C(9), R(6), "N"))):
        s.c(cref, "330n/16V/X7R", f"H2P{k}_RX_{pol}", f"{a}RX_{pol}", at=(206, y0 + 38 + 10 * i), rot=90)
        s.r(rref, "220k", f"{a}RX_{pol}", "GND", at=(228, y0 + 38 + 10 * i), rot=90)

    # ---- ESD
    def esd(ref, at, p1, n1, p2, n2):
        nets = {"1": p1, "10": p1, "2": n1, "9": n1, "4": p2, "7": p2, "5": n2, "6": n2, "3": "GND", "8": "GND"}
        s.part(ref, "Power_Protection:TPD4E05U06DQA", "Package_SON:USON-10_2.5x1.0mm_P0.5mm", "TPD4E05U06", at=at, nets=nets, **ESD)

    esd(f"D{1101 + 2 * (k - 1)}", (206, y0 + 70), a + "TX_P", a + "TX_N", a + "RX_P", a + "RX_N")
    esd(f"D{1102 + 2 * (k - 1)}", (246, y0 + 70), a + "D_P", a + "D_N", "NC", "NC")

    # ---- connector + shield
    s.part(f"J{1100 + k}", "Connector:USB3_A", "hub_data:USB3_A_XKB_U231-091N-1BLRC19", "USB3.0-A", at=(282, y0 + 36),
           mirror=True, nets={"1": vbus, "2": a + "D_N", "3": a + "D_P", "4": "GND", "5": a + "RX_N", "6": a + "RX_P",
                              "7": "GND", "8": a + "TX_N", "9": a + "TX_P", "SH": a + "SHIELD"},
           lcsc="C2880601", mpn="U231-091N-1BLRC19-F1", mfr="XKB Connectivity", desc="USB 3.0 Type-A receptacle, THT",
           ds="https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/C2880601.pdf")
    for x in (282, 284):
        s.wire((x, y0 + 50), (x, y0 + 52))
    s.wire((282, y0 + 52), (284, y0 + 52))
    s.wire((286, y0 + 50), (286, y0 + 58), (294, y0 + 58))
    s.r(R(7), "330", a + "SHIELD", "GND", at=(278, y0 + 72))
    s.c(C(10), "100n/50V/X7R", a + "SHIELD", "GND", at=(298, y0 + 72))


def build():
    s = Sheet("usba", "USB-A ports 1 and 2 (USB 3.0, BC1.2 CDP)", paper="A3")
    port(s, 1, 10)
    port(s, 2, 104)
    s.part("U1103", "Amplifier_Current:INA2180AxxDGK", "Package_SO:VSSOP-8_3x3mm_P0.65mm", "INA2180A2", at=(130, 84),
           nets={"4": "GND", "8": "+3V3"}, unit=3, lcsc="C2058508", mpn="INA2180A2IDGKR", mfr="Texas Instruments",
           desc="Dual current-sense amplifier, 50 V/V", ds="https://www.ti.com/lit/ds/symlink/ina2180.pdf")
    s.c("C1121", C100N, "+3V3", "GND", at=(150, 84))
    s.wire((130, 78), (130, 74))
    return [s]
