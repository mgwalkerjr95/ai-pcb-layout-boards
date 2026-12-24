"""+1V2 buck from +24V, +3V3 buck from +5V, VIN_SENSE divider. (POWER owner, refs 150-199)"""
from dsl import Sheet

BUCK33 = dict(value="TPS62A03DRLR", lcsc="C42482209", mpn="TPS62A03DRLR", mfr="Texas Instruments",
              desc="5.5V 3A sync buck 2.2MHz with PG", ds="https://www.ti.com/lit/ds/symlink/tps62a03.pdf")
IND33 = dict(fp="Inductor_SMD:L_1008_2520Metric", value="1u", lcsc="C22400405", mpn="FTC252012S1R0MBCD", mfr="cjiang",
             desc="1uH molded 2.5x2.0x1.2, 16mOhm, 5.2A / 6.5A", ds="https://www.lcsc.com/datasheet/C22400405.pdf")
IND12 = dict(fp="Inductor_SMD:L_Sunlord_MWSA0503S", value="3u3", lcsc="C408409", mpn="MWSA0503S-3R3MT", mfr="Sunlord",
             desc="3.3uH molded 5.4x5.2x3, DCR 38mOhm max, Isat 6A typ (4.8A), Irms 5.5A typ",
             ds="https://www.lcsc.com/datasheet/C408409.pdf")


def rail12(s):
    """+1V2 from +24V: LMR33630A (400 kHz, power good)."""
    s.part("U150", "hub_power:LMR33630", "Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm_ThermalVias", "LMR33630ADDAR",
           at=(98, 72), nets={"2": "+24V", "3": "EN12", "6": "VCC12", "7": "BOOT12", "8": "SW12", "5": "FB12",
                              "4": "PG_1V2", "1": "GND", "9": "GND"},
           lcsc="C841384", mpn="LMR33630ADDAR", mfr="Texas Instruments", desc="36V 3A sync buck 400kHz with PG, HSOIC-8",
           ds="https://www.ti.com/lit/ds/symlink/lmr33630.pdf")
    # input: pins at x = 90 (left) and 106 (right), VIN y = 68, EN y = 72, VCC y = 76
    s.c("C150", "10u/50V/X5R", a="+24V", b="GND", at=(28, 71), pkg="1206")
    s.c("C151", "220n/50V/X7R", a="+24V", b="GND", at=(48, 71), pkg="0603")
    s.wire((22, 68), (90, 68))
    s.r("R153", "100k/1%", a="+24V", b="EN12", at=(68, 82))
    s.r("R154", "7k5/1%", a="EN12", b="GND", at=(68, 92))
    s.wire((90, 72), (78, 72), (78, 87), (68, 87))
    s.wire((68, 85), (68, 89))
    s.c("C153", "1u/25V/X5R", a="VCC12", b="GND", at=(86, 88))
    s.wire((90, 76), (86, 76), (86, 85))
    # boot capacitor and inductor
    s.c("C152", "100n/50V/X7R", a="BOOT12", b="SW12", at=(116, 62), rot=90)
    s.part("L150", "Device:L", at=(130, 72), rot=90, nets={"1": "SW12", "2": "+1V2"}, **IND12)
    s.wire((106, 68), (108, 68), (108, 62), (113, 62))
    s.wire((119, 62), (122, 62), (122, 72))
    s.wire((106, 72), (127, 72))
    # feedback: 1.0 V x (1 + 22k/100k) = 1.22 V
    s.r("R150", "22k/1%", a="+1V2", b="FB12", at=(148, 76))
    s.r("R151", "100k/1%", a="FB12", b="GND", at=(148, 88))
    s.wire((106, 76), (112, 76), (112, 82), (148, 82))
    s.wire((148, 79), (148, 85))
    s.wire((148, 72), (148, 73))
    # power good -> enables the +3V3 buck
    s.r("R152", "100k", a="+5V", b="PG_1V2", at=(122, 94))
    s.wire((106, 78), (108, 78), (108, 97), (122, 97))
    for i, x in enumerate((168, 188, 208, 228, 248)):
        s.c(f"C{154 + i}", "22u/25V/X5R", a="+1V2", b="GND", at=(x, 75), pkg="0805")
    s.wire((133, 72), (248, 72))
    s.box(16, 46, 284, 104, "+1V2 core rail: 24 V -> 1.22 V, 2 A (comes up first)")
    s.text(166, 88, "+1V2 = 1.0 V x (1 + 22k/100k) = 1.22 V (1.20..1.24 V), 400 kHz, on-time 110..130 ns\n"
                    "Two USB5744: 1.38 A typ, design worst case 2.0 A, converter 3 A\n"
                    "EN: on above 17.6 V, off below 16.2 V (waits for the input soft start)\n"
                    "PG goes high at about 92..97 % of 1.22 V and enables the +3V3 buck", 1.27)


def rail33(s, y):
    """+3V3 from +5V: TPS62A03."""
    s.c("C160", "22u/25V/X5R", a="+5V", b="GND", at=(28, y + 3), pkg="0805")
    s.c("C161", "100n/50V/X7R", a="+5V", b="GND", at=(48, y + 3))
    s.part("U151", "hub_power:TPS62A03", "Package_TO_SOT_SMD:SOT-563", at=(80, y + 2),
           nets={"3": "+5V", "4": "PG_1V2", "2": "SW33", "5": "FB33", "6": "NC", "1": "GND"}, **BUCK33)
    s.part("L151", "Device:L", at=(96, y), rot=90, nets={"1": "SW33", "2": "+3V3"}, **IND33)
    s.c("C162", "10p/50V/C0G", a="+3V3", b="FB33", at=(110, y + 7))
    s.r("R160", "100k/1%", a="+3V3", b="FB33", at=(128, y + 7))
    s.r("R161", "22k/1%", a="FB33", b="GND", at=(128, y + 17))
    s.c("C163", "22u/25V/X5R", a="+3V3", b="GND", at=(148, y + 3), pkg="0805")
    s.c("C164", "22u/25V/X5R", a="+3V3", b="GND", at=(168, y + 3), pkg="0805")
    s.wire((22, y), (74, y))
    s.wire((86, y), (93, y))
    s.wire((99, y), (168, y))
    s.wire((110, y), (110, y + 4))
    s.wire((128, y), (128, y + 4))
    s.wire((86, y + 4), (90, y + 4), (90, y + 12), (128, y + 12))
    s.wire((110, y + 10), (110, y + 12))
    s.wire((128, y + 10), (128, y + 14))
    s.box(16, y - 16, 232, y + 30, "+3V3 rail: 5 V -> 3.33 V (enabled by 1V2 power good)")
    s.text(182, y + 8, "+3V3 = 0.6 V x (1 + 100k/22k) = 3.33 V\nLoad budget 0.45 A, converter 3 A", 1.27)


def build():
    s = Sheet("power_logic", "+1V2 and +3V3 rails, VIN sense", paper="A3")
    rail12(s)
    rail33(s, 128)
    s.text(16, 162, "Sequencing: USB5744 DS table 10-5 wants VDD33 to rise no earlier than VDD12.\n"
                    "Hub RESET_N / HUB_RST_N must be referenced to +3V3 so it rises after it.", 1.27)

    # VIN_SENSE: 24 V -> 2.18 V
    s.r("R170", "100k/1%", a="+24V", b="VIN_SENSE", at=(248, 126))
    s.r("R171", "10k/1%", a="VIN_SENSE", b="GND", at=(248, 136))
    s.c("C170", "100n/50V/X7R", a="VIN_SENSE", b="GND", at=(262, 136))
    s.wire((248, 129), (248, 133))
    s.wire((248, 131), (274, 131))
    s.wire((262, 131), (262, 133))
    s.box(238, 112, 290, 158, "VIN sense")
    s.text(241, 146, "x 1/11:\n24 V = 2.18 V\n30 V = 2.73 V", 1.27)

    s.flag("+1V2", (298, 62))
    s.flag("+3V3", (310, 62))
    s.text(294, 52, "ERC flags", 1.27)
    return [s]
