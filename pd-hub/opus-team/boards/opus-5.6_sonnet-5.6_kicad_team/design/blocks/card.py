"""SD card reader: GL3224-OIY04 on hub 2 port 4, full-size push-push socket (data agent).

The GL3224 takes +5 V only: its own regulators make 3.3 V (CARD_3V3) and 1.2 V (CARD_1V2) and its internal
MOSFET switches the card supply (SD_VCC). No reset pin, no external flash needed (mask ROM)."""
from dsl import Sheet, EXTRA_GLOBALS

EXTRA_GLOBALS.update(f"{s}_{p}" for s in ("H2P4_RX", "CARD_RX", "CARD_D") for p in "PN")

C100N = "100n/16V/X7R"
GL_DS = "https://datasheet.lcsc.com/lcsc/GL3224-OIY04_C157357.pdf"
ESD = dict(lcsc="C138714", mpn="TPD4E05U06DQAR", mfr="Texas Instruments", desc="4-channel ESD array, 0.5 pF, flow-through",
           ds="https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf")


def build():
    s = Sheet("card", "SD card reader (GL3224, USB 3 device on hub 2 port 4)", paper="A3")

    u = {"32": "CARD_D_P", "31": "CARD_D_N", "5": "CARD_RX_P", "4": "CARD_RX_N", "2": "GLTX_P", "1": "GLTX_N",
         "6": "GL_X1", "7": "GL_X2", "9": "GL_RTERM", "13": "NC", "12": "NC", "11": "NC",
         "10": "GL_SPI_MISO", "14": "NC",
         "26": "CARD_VDD", "24": "CARD_VUHSI", "20": "SD_CLK", "21": "SD_CMD", "19": "SD_D0", "18": "SD_D1",
         "23": "SD_D2", "22": "SD_D3", "29": "SD_CD_N", "28": "SD_WP",
         "15": "+5V", "16": "CARD_3V3", "25": "CARD_3V3", "8": "CARD_3V3", "30": "CARD_3V3",
         "17": "CARD_1V2", "3": "CARD_1V2", "27": "GND", "33": "GND"}
    s.part("U1001", "hub_data:GL3224-OIY", "Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.1x3.1mm_ThermalVias",
           "GL3224-OIY04", at=(140, 90), nets=u, lcsc="C157357", mpn="GL3224-OIY04", mfr="Genesys Logic",
           desc="USB 3.0 SD 3.0 UHS-I card reader", ds=GL_DS)
    for x in (136, 138, 140, 142):
        s.wire((x, 68), (x, 66))
    s.wire((136, 66), (138, 66))
    s.wire((138, 66), (140, 66))
    s.wire((140, 66), (142, 66))
    for x in (146, 148):
        s.wire((x, 68), (x, 66))
    s.wire((146, 66), (148, 66))
    s.wire((148, 66), (162, 66))

    for x in (140, 142):
        s.wire((x, 110), (x, 112))
    s.wire((140, 112), (142, 112))
    for y in (80, 82):
        s.wire((120, y), (108, y))
    for y in (82, 88):
        s.wire((222, y), (212, y))

    # ------------------------------------------------------------ supply capacitors
    s.box(14, 14, 250, 50, "Supplies: +5V in; CARD_3V3 and CARD_1V2 are GL3224 regulator outputs (do not tie to board rails)")
    caps = [("C1001", "4.7u/16V/X5R", "+5V", "0603", "pin 15"), ("C1002", C100N, "+5V", "0402", "pin 15"),
            ("C1003", "10u/10V/X5R", "CARD_3V3", "0603", "pin 16"), ("C1004", C100N, "CARD_3V3", "0402", "pin 16"),
            ("C1005", C100N, "CARD_3V3", "0402", "pin 25"), ("C1006", C100N, "CARD_3V3", "0402", "pin 8"),
            ("C1007", C100N, "CARD_3V3", "0402", "pin 30"), ("C1008", "1u/16V/X7R", "CARD_1V2", "0402", "pin 17"),
            ("C1009", C100N, "CARD_1V2", "0402", "pin 3"), ("C1010", "1u/16V/X7R", "CARD_VUHSI", "0402", "pin 24"),
            ("C1011", "10u/10V/X5R", "CARD_VDD", "0603", "SD VDD"), ("C1012", C100N, "CARD_VDD", "0402", "SD VDD")]
    for i, (ref, val, net, pkg, where) in enumerate(caps):
        x = 28 + 18 * i
        s.c(ref, val, net, "GND", at=(x, 33), pkg=pkg)
        s.text(x - 5, 43, where, size=1.0)

    # ------------------------------------------------------------ clock, RTERM, SPI
    s.box(14, 56, 100, 112, "25 MHz crystal and reference resistor")
    s.part("Y1001", "Device:Crystal_GND24", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", "25MHz", at=(46, 76),
           nets={"1": "GL_X1", "3": "GL_X2", "2": "GND", "4": "GND"}, lcsc="C9006", mpn="X322525MOB4SI", mfr="YXC",
           desc="25 MHz crystal, CL 12 pF, +/-10 ppm, 3225")
    s.c("C1013", "18p/50V/C0G", "GL_X1", "GND", at=(30, 82))
    s.c("C1014", "18p/50V/C0G", "GL_X2", "GND", at=(62, 82))
    s.wire((30, 79), (30, 76), (43, 76))
    s.wire((49, 76), (62, 76), (62, 79))
    s.r("R1001", "680/1%", "GL_RTERM", "GND", at=(88, 82))
    s.text(18, 100, "Keep the crystal fitted (same part as the hubs): the\ndatasheet does not show the chip running without it.", size=1.0)

    s.box(14, 118, 112, 150, "SPI port unused: firmware is in mask ROM")
    s.r("R1002", "10k/1%", "CARD_3V3", "GL_SPI_MISO", at=(40, 134))
    s.text(52, 130, "No external flash fitted. MISO is the only SPI input:\npulled up so it never floats (reads as 'no flash').", size=1.0)

    # ------------------------------------------------------------ socket
    s.box(196, 56, 306, 122, "Full-size SD socket (push-push)")
    j = {"1": "SD_D3", "2": "SD_CMD", "3": "GND", "4": "CARD_VDD", "5": "SD_CLK", "6": "GND", "7": "SD_D0",
         "8": "SD_D1", "9": "SD_D2", "10": "SD_CD_N", "11": "SD_WP", "SH": "GND"}
    s.part("J1001", "hub_data:SD_Socket_CD_WP", "hub_data:SD_XUNPU_SD-106M", "SD-106M", at=(234, 90), nets=j,
           lcsc="C266603", mpn="SD-106M", mfr="XUNPU", desc="SD card socket, push-push, CD + WP switches",
           ds="https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=C266603")
    s.text(250, 78, "CD switch closes to ground when a card\nis in: SD_CDZ = 0 = card present.\n"
                    "WP switch closes when the card tab is\nunlocked: SD_WP = 0 = writable.\n"
                    "Both inputs have GL3224 pull-ups;\nso do CMD, CLK and DAT.", size=1.0)

    def esd(ref, at, a, b, c, d):
        nets = {"1": a, "10": a, "2": b, "9": b, "4": c, "7": c, "5": d, "6": d, "3": "GND", "8": "GND"}
        s.part(ref, "Power_Protection:TPD4E05U06DQA", "Package_SON:USON-10_2.5x1.0mm_P0.5mm", "TPD4E05U06", at=at, nets=nets, **ESD)

    s.box(196, 128, 306, 164, "ESD at the socket")
    esd("D1001", (222, 146), "SD_CMD", "SD_CLK", "SD_D0", "SD_D1")
    esd("D1002", (272, 146), "SD_D2", "SD_D3", "SD_CD_N", "SD_WP")

    # ------------------------------------------------------------ TX AC coupling
    s.box(122, 128, 188, 164, "SuperSpeed TX AC coupling")
    s.c("C1016", C100N, "GLTX_P", "H2P4_RX_P", at=(154, 141), rot=90)
    s.c("C1017", C100N, "GLTX_N", "H2P4_RX_N", at=(154, 153), rot=90)
    return [s]
