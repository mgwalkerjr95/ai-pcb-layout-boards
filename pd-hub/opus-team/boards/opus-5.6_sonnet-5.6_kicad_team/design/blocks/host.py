"""Upstream (computer) port: USB-C receptacle, ESD, HD3SS3220 strapped UFP only, VBUS sense (data agent).

The hub never sources VBUS or VCONN and drives nothing into an unpowered or attached computer."""
from dsl import Sheet, EXTRA_GLOBALS

EXTRA_GLOBALS.update(f"{s}_{p}" for s in ("UP_SSTX", "UP_SSRX", "UP_D") for p in "PN")

ESD = dict(lcsc="C138714", mpn="TPD4E05U06DQAR", mfr="Texas Instruments", desc="4-channel ESD array, 0.5 pF, flow-through",
           ds="https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf")


def build():
    s = Sheet("host", "Upstream USB-C port (UFP only) and SuperSpeed orientation mux", paper="A3")

    def esd(ref, at, a, b, c, d):
        nets = {"1": a, "10": a, "2": b, "9": b, "4": c, "7": c, "5": d, "6": d, "3": "GND", "8": "GND"}
        s.part(ref, "Power_Protection:TPD4E05U06DQA", "Package_SON:USON-10_2.5x1.0mm_P0.5mm", "TPD4E05U06", at=at, nets=nets, **ESD)

    # ------------------------------------------------------------ receptacle + ESD
    s.box(14, 14, 120, 132, "Host receptacle and ESD")
    j = {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "SH": "SHIELD",
         "A4": "VBUS_HOST", "A9": "VBUS_HOST", "B4": "VBUS_HOST", "B9": "VBUS_HOST",
         "A5": "CC1", "B5": "CC2", "A6": "UP_D_P", "B6": "UP_D_P", "A7": "UP_D_N", "B7": "UP_D_N",
         "A8": "NC", "B8": "NC",
         "A2": "CTX1_P", "A3": "CTX1_N", "B11": "CRX1_P", "B10": "CRX1_N",
         "B2": "CTX2_P", "B3": "CTX2_N", "A11": "CRX2_P", "A10": "CRX2_N"}
    s.part("J701", "Connector:USB_C_Receptacle", "hub_data:USB_C_Amphenol_12401832E402A", "12401832E402A", at=(36, 68), nets=j,
           lcsc="C464604", mpn="12401832E402A", mfr="Amphenol ICC", desc="USB-C 24P receptacle, 5 A",
           ds="https://datasheet.lcsc.com/datasheet/pdf/8b6888d7b6a4bb99075df1bfa86f711b.pdf")
    s.wire((48, 58), (50, 58), (50, 60), (48, 60))
    s.wire((50, 60), (52, 60))
    s.wire((48, 62), (50, 62), (50, 64), (48, 64))
    s.wire((50, 64), (52, 64))
    # channel order below matches the pad order at the receptacle with each array placed at rot 90
    esd("D701", (96, 36), "CTX1_N", "CTX1_P", "CRX1_N", "CRX1_P")
    esd("D702", (96, 64), "CTX2_P", "CTX2_N", "CRX2_P", "CRX2_N")
    esd("D703", (96, 92), "UP_D_N", "UP_D_P", "CC2", "CC1")
    s.text(64, 108, "ESD arrays at the receptacle, routed flow-through\n(1-10, 2-9, 4-7, 5-6 share a net).\nSBU1/2 not connected.", size=1.27)

    # ------------------------------------------------------------ HD3SS3220
    s.box(124, 14, 306, 98, "HD3SS3220: UFP only, GPIO mode, no firmware")
    u = {"17": "MTX1_N", "16": "MTX1_P", "15": "CRX1_N", "14": "CRX1_P",     # pair 1 P/N swapped on purpose (see note)
         "21": "MTX2_P", "20": "MTX2_N", "19": "CRX2_P", "18": "CRX2_N",
         "2": "CC1", "1": "CC2", "5": "HVBUS_DET",
         "6": "UP_SSTX_N", "7": "UP_SSTX_P", "9": "UP_SSRX_N", "10": "UP_SSRX_P",   # P/N crossed for layout
         "4": "GND", "22": "NC", "3": "NC", "29": "GND", "12": "GND", "11": "DIR",
         "25": "NC", "26": "NC", "23": "NC", "27": "NC", "24": "NC",
         "8": "+3V3", "30": "+5V", "13": "GND", "28": "GND", "31": "GND"}
    s.part("U701", "hub_data:HD3SS3220", "Package_DFN_QFN:Texas_RNH0030A_WQFN-30-1EP_2.5x4.5mm_P0.4mm_EP1.2x3.2mm_ThermalVias",
           "HD3SS3220", at=(184, 56), nets=u, lcsc="C165155", mpn="HD3SS3220RNHR", mfr="Texas Instruments",
           desc="USB-C port controller + SS mux", ds="https://www.ti.com/lit/ds/symlink/hd3ss3220.pdf")
    s.r("R701", "887k/1%", "VBUS_HOST", "HVBUS_DET", at=(150, 64), rot=90)
    s.r("R702", "200k", "DIR", "+3V3", at=(222, 58), rot=90)
    for x in (182, 184, 186):
        s.wire((x, 74), (x, 76))
    s.wire((182, 76), (186, 76))
    s.c("C705", "100n/16V/X7R", "+3V3", "GND", at=(232, 80))
    s.c("C706", "100n/16V/X7R", "+5V", "GND", at=(256, 80))
    s.c("C707", "1u/16V/X7R", "+5V", "GND", at=(276, 80))
    s.text(240, 30, "PORT = GND: UFP only (presents Rd, never Rp\nor VCONN). ENn_CC, ENn_MUX = GND (always on).\n"
                    "ADDR open: GPIO mode. CURRENT_MODE open.\nRXp/n and RX1/RX2 need no capacitors: the\nhost couples them and the hub biases them.\n"
                    "TX1, RX1 and the hub-side pairs have P/N crossed\n"
                    "at U701 on purpose (the mux ignores polarity,\nUSB 3 receivers invert it).", size=1.27)

    # ------------------------------------------------------------ TX AC coupling
    s.box(124, 102, 200, 160, "TX AC coupling (mux to receptacle)")
    for i, (ref, stem) in enumerate((("C701", "TX1_P"), ("C702", "TX1_N"), ("C703", "TX2_P"), ("C704", "TX2_N"))):
        s.c(ref, "100n/16V/X7R", "M" + stem, "C" + stem, at=(160, 116 + 10 * i), rot=90, pkg="0402")

    # ------------------------------------------------------------ VBUS sense
    s.box(14, 136, 120, 196, "VBUS_HOST: sense only")
    s.wire((26, 154), (78, 154))
    s.wire((35, 166), (40, 166), (40, 154))
    s.part("D704", "Device:D_Zener", "Diode_SMD:D_SOD-523", "PESD24VS1UB", at=(32, 166), rot=180,
           nets={"1": "VBUS_HOST", "2": "GND"}, lcsc="C85382", mpn="PESD24VS1UB,115", mfr="Nexperia",
           desc="24 V stand-off TVS", ds="https://assets.nexperia.com/documents/data-sheet/PESD24VS1UB.pdf")
    s.c("C708", "4.7u/25V/X5R", "VBUS_HOST", "GND", at=(58, 157), pkg="0805")
    s.r("R703", "1M/1%", "VBUS_HOST", "VBUS_HOST_DET", at=(78, 157))
    s.r("R704", "2.2M/1%", "VBUS_HOST_DET", "GND", at=(78, 169))
    s.c("C709", "100n/16V/X7R", "VBUS_HOST_DET", "GND", at=(96, 169))
    s.wire((78, 160), (78, 166))
    s.wire((78, 163), (110, 163))
    s.wire((96, 163), (96, 166))
    s.text(18, 182, "4.7 uF is within the 1-10 uF a USB sink may present.\nHub1 VBUS_DET divider is on the hub1 sheet.\n"
                    "VBUS_HOST_DET = 0.69 x VBUS (3.4 V at 5 V). High values so an\nMCU pin driven high cannot lift VBUS_HOST above 0.3 V.", size=1.27)

    # ------------------------------------------------------------ shield
    s.box(124, 164, 200, 196, "Shield to ground")
    s.r("R705", "330", "SHIELD", "GND", at=(146, 179))
    s.c("C710", "100n/50V/X7R", "SHIELD", "GND", at=(172, 179))
    return [s]
