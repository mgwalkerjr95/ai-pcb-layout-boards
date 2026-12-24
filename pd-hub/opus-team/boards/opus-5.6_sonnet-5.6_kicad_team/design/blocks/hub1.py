"""The two USB5744 hubs (data agent). One function, two sheets: hub1 (refs 8xx) and hub2 (refs 9xx).

HUB1: upstream = host port. Port 1 = C1, port 2 = C2, port 3 = HUB2, port 4 disabled. Straps only, no firmware.
HUB2: upstream = HUB1 port 3. Port 1 = A1 (CDP), port 2 = A2 (CDP), port 3 disabled, port 4 = card reader.
      Straps only with a blank MCU; SMBus slave (0x2D) when the MCU powers the I2C2 pull-ups before reset is released."""
from dsl import Sheet, EXTRA_GLOBALS

EXTRA_GLOBALS.update(f"{s}_{p}" for s in ("UP_SSTX", "UP_SSRX", "UP_D", "H2UP_RX", "H1P3_RX", "H2UP_D",
                                          "H2P1_TX", "H2P1_RX", "A1_D", "H2P2_TX", "H2P2_RX", "A2_D",
                                          "H2P4_RX", "CARD_RX", "CARD_D") for p in "PN")
EXTRA_GLOBALS.update(["HUBS_RESET_N", "HUB2_VBUS_DET"])

C100N = "100n/16V/X7R"
C10U = "10u/10V/X5R"
DS = "https://ww1.microchip.com/downloads/en/DeviceDoc/00001855.pdf"


def pair(pins, stem):
    return {pins[0]: stem + "_P", pins[1]: stem + "_N"}


def hub(n):
    b = 700 + 100 * n                      # 800 / 900
    R = lambda i: f"R{b + i}"
    C = lambda i: f"C{b + i}"
    h = f"H{n}_"
    title = ("Hub 1 (USB5744): host -> C1, C2, hub 2" if n == 1
             else "Hub 2 (USB5744): USB-A 1, USB-A 2, card reader")
    s = Sheet(f"hub{n}", title, paper="A3")

    nets = {}
    if n == 1:
        nets.update(pair(("45", "46"), "UP_D"))
        nets.update(pair(("47", "48"), "UP_SSTX"))
        nets.update(pair(("50", "51"), "UP_SSRX"))
        # port 1 -> C1, port 2 -> C2
        for k, (d, t, r, prt) in ((1, (("1", "2"), ("3", "4"), ("6", "7"), "36")), (2, (("8", "9"), ("10", "11"), ("13", "14"), "35"))):
            nets.update(pair(d, f"PD{k}_D"))
            nets.update(pair(t, f"PD{k}_SSTX"))
            nets.update(pair(r, f"PD{k}_SSRX"))
            nets[prt] = "NC"
        # port 3 -> hub 2
        nets.update(pair(("17", "18"), "H2UP_D"))
        nets.update(pair(("19", "20"), "H1P3_TX"))
        nets.update(pair(("22", "23"), "H1P3_RX"))
        nets["34"] = "HUB2_VBUS_DET"
        # port 4 disabled: D+ and D- to 3V3
        nets.update({"24": "+3V3", "25": "+3V3", "26": "NC", "27": "NC", "29": "NC", "30": "NC", "32": "NC"})
        nets.update({"37": "H1_VBUS_DET", "38": "NC", "39": "NC"})
    else:
        nets.update(pair(("45", "46"), "H2UP_D"))
        # P/N deliberately crossed on both SuperSpeed pairs to hub 1 (flat routing; USB 3 receivers invert polarity)
        nets.update(pair(("48", "47"), "H2UP_TX"))
        nets.update(pair(("51", "50"), "H2UP_RX"))
        nets.update(pair(("1", "2"), "A1_D"))
        nets.update(pair(("3", "4"), "H2P1_TX"))
        nets.update(pair(("6", "7"), "H2P1_RX"))
        nets["36"] = "USBA1_FAULT_N"
        nets.update(pair(("8", "9"), "A2_D"))
        nets.update(pair(("10", "11"), "H2P2_TX"))
        nets.update(pair(("13", "14"), "H2P2_RX"))
        nets["35"] = "USBA2_FAULT_N"
        # port 3 disabled
        nets.update({"17": "+3V3", "18": "+3V3", "19": "NC", "20": "NC", "22": "NC", "23": "NC", "34": "NC"})
        nets.update(pair(("24", "25"), "CARD_D"))
        nets.update(pair(("26", "27"), "H2P4_TX"))
        nets.update(pair(("29", "30"), "H2P4_RX"))
        nets["32"] = "NC"
        nets.update({"37": "HUB2_VBUS_DET", "38": "I2C2_SCL", "39": "I2C2_SDA"})
    nets.update({"40": h + "CFG_BC_EN", "41": h + "CFG_NON_REM", "42": "HUBS_RESET_N",
                 "54": h + "XTALI", "53": h + "XTALO", "56": h + "RBIAS", "52": "GND", "57": "GND"})
    for p in ("16", "31", "44", "55"):
        nets[p] = "+3V3"
    for p in ("5", "12", "15", "21", "28", "33", "43", "49"):
        nets[p] = "+1V2"

    # ------------------------------------------------------------ hub IC
    s.part(f"U{b+1}", "hub_data:USB5744", "hub_data:VQFN-56_7x7mm_P0.4mm_EP4.6_USB5744", "USB5744-I/2G", at=(150, 106),
           nets=nets, lcsc="C633621", mpn="USB5744-I/2G", mfr="Microchip", desc="4-port USB 3.2 Gen1 hub", ds=DS)
    for x in (138, 140, 142, 144, 148, 150, 152, 154, 156, 158, 160, 162):
        s.wire((x, 70), (x, 68))
    s.wire((138, 68), (144, 68))
    s.wire((148, 68), (162, 68))

    # ------------------------------------------------------------ decoupling
    s.box(196, 14, 308, 84, "Decoupling: one 100 nF at every supply pin")
    for i in range(4):
        s.c(C(1 + i), C100N, "+3V3", "GND", at=(212 + 16 * i, 34))
    s.c(C(5), C10U, "+3V3", "GND", at=(212 + 64, 34), pkg="0603")
    for i in range(8):
        x, y = 212 + 16 * (i % 4), 54 + 16 * (i // 4)
        s.c(C(6 + i), C100N, "+1V2", "GND", at=(x, y))
    s.c(C(14), C10U, "+1V2", "GND", at=(276, 54), pkg="0603")
    s.c(C(15), C10U, "+1V2", "GND", at=(276, 70), pkg="0603")

    s.text(200, 80, f"{C(1)}-{C(4)}: pins 16, 31, 44, 55.  {C(6)}-{C(13)}: pins 5, 12, 15, 21, 28, 33, 43, 49.", size=1.0)

    # longer stubs where a local label would run into a neighbouring global label
    for y in ((110, 112) if n == 1 else (126, 128)):
        s.wire((174, y), (190, y))
    if n == 2:
        for x, y in ((112, 78), (112, 80), (110, 108), (110, 110)):
            s.wire((126, y), (x, y))

    # ------------------------------------------------------------ clock, bias
    s.box(14, 14, 90, 56, "25 MHz crystal and RBIAS")
    s.part(f"Y{b+1}", "Device:Crystal_GND24", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", "25MHz", at=(46, 34),
           nets={"1": h + "XTALI", "3": h + "XTALO", "2": "GND", "4": "GND"}, lcsc="C9006", mpn="X322525MOB4SI",
           mfr="YXC", desc="25 MHz crystal, CL 12 pF, +/-10 ppm, ESR 50 ohm, 3225")
    s.c(C(16), "18p/50V/C0G", h + "XTALI", "GND", at=(30, 40))
    s.c(C(17), "18p/50V/C0G", h + "XTALO", "GND", at=(62, 40))
    s.wire((30, 37), (30, 34), (43, 34))
    s.wire((49, 34), (62, 34), (62, 37))
    s.r(R(1), "12k/1%", h + "RBIAS", "GND", at=(80, 40))
    s.text(18, 49, "Load = 18 pF / 2 + about 3 pF pin and board = 12 pF.", size=1.0)

    # ------------------------------------------------------------ straps
    s.box(14, 60, 90, 104, "Configuration straps")
    bc = "200k" if n == 1 else "10k"
    s.r(R(2), bc + "/1%", h + "CFG_BC_EN", "GND", at=(34, 80))
    s.r(R(3), "200k/1%", h + "CFG_NON_REM", "GND", at=(68, 80))
    if n == 1:
        s.text(18, 90, "CFG_BC_EN 200k down: no charging ports (C1/C2 are PD).\n"
                       "CFG_NON_REM 200k down: all ports removable.\n"
                       "No pull-ups on SPI_CLK/DO: SPI mode, no ROM,\nruns from straps with no MCU.", size=1.0)
    else:
        s.text(18, 90, "CFG_BC_EN 10k down: ports 1 and 2 are CDP (DCP\nwith no host). CFG_NON_REM 200k down.\n"
                       "SMBus slave only if SMCLK/SMDAT are pulled up at\nreset (I2C2_PU on the MCU sheet).", size=1.0)

    # ------------------------------------------------------------ reset, VBUS_DET
    s.box(14, 108, 90, 196 if n == 1 else 144, "Reset" + (" and upstream VBUS detect" if n == 1 else ""))
    if n == 1:
        s.r(R(4), "1k/1%", "HUB_RST_N", "HUBS_RESET_N", at=(40, 132), rot=90)
        s.r(R(5), "10k/1%", "+3V3", "HUBS_RESET_N", at=(60, 125))
        s.c(C(18), "4.7u/10V/X5R", "HUBS_RESET_N", "GND", at=(60, 141), pkg="0603")
        s.wire((43, 132), (60, 132))
        s.wire((60, 132), (78, 132))
        s.wire((60, 128), (60, 132))
        s.wire((60, 132), (60, 138))
        s.text(18, 146, "RC holds both hubs in reset about 45 ms after 3V3,\nMCU or not. The MCU (open drain) can reset them.", size=1.0)
        s.r(R(6), "43k/1%", "VBUS_HOST", "H1_VBUS_DET", at=(50, 168))
        s.r(R(7), "49.9k/1%", "H1_VBUS_DET", "GND", at=(50, 180))
        s.wire((50, 171), (50, 174))
        s.wire((50, 174), (50, 177))
        s.wire((50, 174), (70, 174))
        s.text(18, 190, "5 V host VBUS -> 2.7 V on VBUS_DET.", size=1.0)
    else:
        s.text(18, 120, "RESET_N is shared with hub 1 (RC on the hub1 sheet).\n\nVBUS_DET = hub 1 PRT_CTL3 (port power of the port\n"
                        "this hub hangs on): 50k pull-up when on, low when off.", size=1.0)

    if n == 2:
        s.text(100, 190, "Pins 47/48 and 50/51: P and N are crossed on purpose\n(SuperSpeed only; D+/D- are never swapped).", size=1.0)

    # ------------------------------------------------------------ AC coupling of hub-to-hub / hub-to-device pairs
    s.box(196, 150, 308 if n == 2 else 260, 196, "TX AC coupling")
    if n == 1:
        caps = [(C(19), "H1P3_TX_P", "H2UP_RX_P"), (C(20), "H1P3_TX_N", "H2UP_RX_N")]
    else:
        caps = [(C(19), "H2UP_TX_P", "H1P3_RX_P"), (C(20), "H2UP_TX_N", "H1P3_RX_N"),
                (C(21), "H2P4_TX_P", "CARD_RX_P"), (C(22), "H2P4_TX_N", "CARD_RX_N")]
    for i, (ref, a, z) in enumerate(caps):
        x, y = 228 + 54 * (i // 2), 166 + 14 * (i % 2)
        s.c(ref, C100N, a, z, at=(x, y), rot=90)
    return s


def build():
    return [hub(1), hub(2)]
