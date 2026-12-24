"""USB-C PD output ports 1 and 2 (PD agent). One function, two sheets: pdport1 (refs 5xx), pdport2 (6xx)."""
from dsl import Sheet, EXTRA_GLOBALS

SIGS = ("CC1", "CC2", "IMON", "VBUS_SNS", "TCPP_EN", "MUX_SEL", "MUX_OE_N", "VCONN1_EN", "VCONN2_EN")
EXTRA_GLOBALS.update(f"PD{n}_{k}" for n in (1, 2) for k in SIGS)

C100N = "100n/50V/X7R"


def port(n):
    b = 400 + 100 * n                      # 500 / 600
    R = lambda i: f"R{b + i}"
    C = lambda i: f"C{b + i}"
    P = f"PD{n}_"                          # inter-sheet names
    vpd, vbus = f"VPD{n}", f"VBUS_C{n}"
    s = Sheet(f"pdport{n}", f"USB-C PD output port {n} (source only, 5/9/15 V 3 A, 20 V 2.25 A)", paper="A3")

    # ------------------------------------------------------------- VBUS power path
    s.box(14, 14, 252, 62, "VBUS switch: back-to-back NFETs, 10 mOhm OCP shunt, TVS, sense dividers")
    fet = dict(lcsc="C205986", mpn="CSD17578Q3A", mfr="Texas Instruments",
               ds="https://www.ti.com/lit/ds/symlink/csd17578q3a.pdf", desc="30V 9.4mOhm@4.5V N-MOSFET SON3.3x3.3")
    s.part(f"Q{b+1}", "hub_pd:CSD17578Q3A", "hub_pd:VSON-8_3.3x3.3mm_Q3A", "CSD17578Q3A", at=(60, 40), rot=90,
           nets={"1": "PSRC", "2": "PSRC", "3": "PSRC", "4": "PGATE", "5": vpd}, **fet)
    s.part(f"Q{b+2}", "hub_pd:CSD17578Q3A", "hub_pd:VSON-8_3.3x3.3mm_Q3A", "CSD17578Q3A", at=(90, 40), rot=90,
           mirror=True, nets={"1": "PSRC", "2": "PSRC", "3": "PSRC", "4": "PGATE", "5": "ISNS"}, **fet)
    s.r(R(1), "10m 1% 0.5W", "ISNS", vbus, at=(114, 38), rot=90, pkg="0805", lcsc="C163089", mpn="RLM10FTSMR010",
        mfr="TA-I Tech", desc="10 mOhm current sense: OCP 3.5-4.5 A, IANA 0.42 V/A")
    s.wire((24, 38), (56, 38))
    s.c(C(1), C100N, vpd, "GND", at=(36, 41))
    s.wire((64, 38), (86, 38))
    s.wire((74, 38), (74, 32))
    s.wire((94, 38), (111, 38))
    s.wire((102, 38), (102, 32))
    s.wire((60, 44), (60, 50), (90, 50), (90, 44))
    s.wire((90, 50), (100, 50))
    s.wire((117, 38), (236, 38))
    s.c(C(2), "2.2u/50V/X7R", vbus, "GND", at=(126, 41), pkg="0805")
    s.c(C(3), C100N, vbus, "GND", at=(146, 41))
    s.part(f"D{b+4}", "hub_pd:ESDA25P35-1U1M", "hub_pd:QFN-2L_1.6x1.0mm_ESDA", "ESDA25P35-1U1M", at=(158, 40),
           nets={"1": vbus, "2": "GND"}, lcsc="C1974707", mpn="ESDA25P35-1U1M", mfr="STMicroelectronics",
           desc="VBUS TVS 22V stand-off (ST reference for TCPP03)",
           ds="https://www.st.com/resource/en/datasheet/esda25p35-1u1m.pdf")
    s.r(R(2), "10k", vbus, "VSENSE", at=(180, 41))
    s.r(R(3), "560", "VSENSE", "GND", at=(180, 47))
    s.wire((180, 44), (188, 44))
    s.r(R(4), "100k", vbus, P + "VBUS_SNS", at=(202, 41))
    s.r(R(5), "10k", P + "VBUS_SNS", "GND", at=(202, 47))
    s.wire((202, 44), (228, 44))
    s.c(C(15), C100N, P + "VBUS_SNS", "GND", at=(214, 47))
    s.text(104, 54, "OVP trip = 1.16 V x (10k+560)/560 = 21.9 V (20.7..23.6 V)\n"
                    "ADC: VBUS/11. FET+shunt at 3 A: 2 x 9.4 m + 10 m = 0.26 W max", size=1.27)

    # ------------------------------------------------------------- TCPP03
    s.box(14, 66, 152, 124, "Type-C port protector TCPP03-M20 (provider path only)")
    s.part(f"U{b+1}", "hub_pd:TCPP03-M20", "hub_pd:QFN-20_4x4mm_P0.5mm_EP2.1_TCPP03", "TCPP03-M20", at=(84, 94),
           nets={"1": P + "CC1", "3": P + "CC2", "20": P + "TCPP_EN", "19": "PD_FLG_N", "4": P + "IMON",
                 "18": "I2C1_SCL", "17": "I2C1_SDA", "16": "GND" if n == 1 else "+3V3",
                 "9": vbus, "10": "ISNS", "5": "PGATE", "6": "PSRC", "7": "NC", "8": "GND",
                 "11": "VSENSE", "15": "CC1c", "13": "CC2c", "14": "CBIAS", "2": "+5V", "12": "GND", "21": "GND"},
           lcsc="C3662955", mpn="TCPP03-M20", mfr="STMicroelectronics", desc="USB-C PD port protection, DRP",
           ds="https://www.st.com/resource/en/datasheet/tcpp03-m20.pdf")
    s.c(C(7), C100N, "+5V", "GND", at=(24, 81))
    s.c(C(8), "1u/25V/X5R", "+5V", "GND", at=(42, 81))
    s.r(R(6), "100k", P + "TCPP_EN", "GND", at=(40, 104), rot=90)
    s.wire((94, 110), (108, 110))
    s.c(C(4), C100N, "CBIAS", "GND", at=(108, 113))
    s.text(110, 76, f"I2C 7-bit address 0x{0x34 if n == 1 else 0x35:02X}\n(I2C_ADD = {'GND' if n == 1 else '3V3'})\n\n"
                    "TCPP VCONN switches unused (40 mA);\nVCC_VCONN = +5V still biases OCP\nGDCg NC, GDCs to GND:\nsink path unused (ST advice)\n\n"
                    "EN low (reset): gate off,\nRd dead-battery on CC", size=1.27)

    # ------------------------------------------------------------- VCONN (1 W), one switch per CC line
    s.box(254, 14, 316, 62, "VCONN 1 W: switch + blocking diode per CC line")
    for i, y in ((1, 24), (2, 46)):
        s.part(f"U{b+2+i}", "hub_pd:RT9742QGJ5", "Package_TO_SOT_SMD:TSOT-23-5", "RT9742QGJ5", at=(290, y),
               nets={"5": "+5V", "4": P + f"VCONN{i}_EN", "1": f"VC{i}", "3": "PD_FLG_N", "2": "GND"},
               lcsc="C426470", mpn="RT9742QGJ5", mfr="Richtek",
               desc="0.5 A load switch, ILIM 0.6-0.8 A, EN active high, output discharge",
               ds="https://datasheet.lcsc.com/datasheet/pdf/7bdd0d19529cce04e4c53456c8bf8000.pdf")
        s.part(f"D{b+4+i}", "Device:D", "Diode_SMD:D_SOD-323", "1N4007WS", at=(308, y - 2), rot=180,
               nets={"2": f"VC{i}", "1": f"CC{i}c"}, lcsc="C193404", mpn="1N4007WS", mfr="MDD",
               desc="1 A 1 kV silicon rectifier SOD-323: blocks VBUS from the VCONN switch",
               ds="https://datasheet.lcsc.com/datasheet/pdf/a952648e4ea7cc7052043f03daa09fa8.pdf")
        s.r(R(9 + i), "100k", P + f"VCONN{i}_EN", "GND", at=(279, y + 9), rot=90)
        s.c(C(16 + i), C100N, f"VC{i}", "GND", at=(303, y + 5))
    s.c(C(16), "10u/25V/X5R", "+5V", "GND", at=(258, 49), pkg="0603")

    # ------------------------------------------------------------- SuperSpeed mux
    s.box(14, 128, 152, 196, "SuperSpeed orientation mux HD3SS3212 + TX AC coupling")
    s.part(f"U{b+2}", "hub_pd:HD3SS3212", "hub_pd:VQFN-20_2.5x4.5mm_RKS_HD3SS3212", "HD3SS3212IRKSR", at=(72, 164),
           nets={"8": P + "SSTX_P", "7": P + "SSTX_N", "4": P + "SSRX_P", "3": P + "SSRX_N",
                 "9": P + "MUX_SEL", "2": P + "MUX_OE_N",
                 "12": P + "MTX1_P", "13": P + "MTX1_N", "14": P + "RX1_P", "15": P + "RX1_N",
                 "16": P + "MTX2_N", "17": P + "MTX2_P", "18": P + "RX2_N", "19": P + "RX2_P",
                 "6": "+3V3", "1": "NC", "10": "NC", "5": "GND", "11": "GND", "20": "GND", "21": "GND"},
           lcsc="C544517", mpn="HD3SS3212IRKSR", mfr="Texas Instruments", desc="USB 3.x 2:1 differential mux",
           ds="https://www.ti.com/lit/ds/symlink/hd3ss3212.pdf")
    # TX AC caps: staggered so the two legs of a pair do not collide
    for ref, x, y, a, nb in ((12, 96, 156, "MTX2_P", "TX2_P"), (11, 134, 158, "MTX2_N", "TX2_N"),
                             (13, 96, 176, "MTX1_N", "TX1_N"), (14, 134, 178, "MTX1_P", "TX1_P")):
        s.c(C(ref), C100N, P + a, P + nb, at=(x, y), rot=90)
    s.c(C(9), C100N, "+3V3", "GND", at=(24, 145))
    s.c(C(10), "1u/25V/X5R", "+3V3", "GND", at=(42, 145))
    s.r(R(8), "10k", "+3V3", P + "MUX_OE_N", at=(28, 182), rot=90)
    s.r(R(9), "100k", P + "MUX_SEL", "GND", at=(40, 190), rot=90)
    s.text(92, 185, "SEL=1: TX1/RX1 (plug CC1)   SEL=0: TX2/RX2 (plug CC2)\nOE# pulled high: mux off until firmware\n"
                    "Mux pin order follows the layout (SLASE74F table 1 note);\nport B (TX2/RX2) pairs are polarity inverted (allowed by USB 3.x)", size=1.27)

    # ------------------------------------------------------------- ESD + connector
    s.box(156, 66, 304, 190, "Receptacle, ESD, CC capacitors")
    nets = {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND",
            "A4": vbus, "A9": vbus, "B4": vbus, "B9": vbus,
            "A5": "CC1c", "B5": "CC2c",
            "A6": P + "D_P", "B6": P + "D_P", "A7": P + "D_N", "B7": P + "D_N",
            "A8": "NC", "B8": "NC",
            "A2": P + "TX1_P", "A3": P + "TX1_N", "B11": P + "RX1_P", "B10": P + "RX1_N",
            "B2": P + "TX2_P", "B3": P + "TX2_N", "A11": P + "RX2_P", "A10": P + "RX2_N",
            "SH": "GND"}
    s.part(f"J{b+1}", "Connector:USB_C_Receptacle", "hub_data:USB_C_Amphenol_12401832E402A", "12401832E402A",
           at=(270, 124), mirror=True, nets=nets, lcsc="C464604", mpn="12401832E402A", mfr="Amphenol ICC",
           desc=f"USB-C 24P receptacle, PD output port {n}",
           ds="https://datasheet.lcsc.com/datasheet/pdf/8b6888d7b6a4bb99075df1bfa86f711b.pdf")

    def esd(ref, at, p1, n1, p2, n2):
        nets = {"1": p1, "10": p1, "2": n1, "9": n1, "4": p2, "7": p2, "5": n2, "6": n2, "3": "GND", "8": "GND"}
        s.part(ref, "Power_Protection:TPD4E05U06DQA", "Package_SON:USON-10_2.5x1.0mm_P0.5mm", "TPD4E05U06DQAR",
               at=at, nets=nets, lcsc="C138714", mpn="TPD4E05U06DQAR", mfr="Texas Instruments",
               desc="4-channel ESD array 0.5 pF", ds="https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf")

    # channel order follows the layout: each array's pins 1,2 are on its left half (seen with the receptacle below)
    esd(f"D{b+1}", (184, 90), P + "TX1_P", P + "TX1_N", P + "RX1_P", P + "RX1_N")
    esd(f"D{b+2}", (184, 124), P + "TX2_N", P + "TX2_P", P + "RX2_N", P + "RX2_P")
    esd(f"D{b+3}", (184, 158), P + "D_P", P + "D_N", "NC", "NC")
    s.c(C(5), "330p/50V/C0G", "CC1c", "GND", at=(220, 175))
    s.c(C(6), "330p/50V/C0G", "CC2c", "GND", at=(244, 175))
    s.text(158, 186, "ESD arrays sit at the receptacle, flow-through. CC: TCPP03 clamps it (+/-8 kV, CBIAS).", size=1.27)
    return s


def build():
    return [port(1), port(2)]
