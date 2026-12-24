"""STM32G0B1CBT6, SWD, nine status LEDs, bus pull-ups (PD agent, refs 200-299)."""
from dsl import Sheet, EXTRA_GLOBALS

SIGS = ("CC1", "CC2", "IMON", "VBUS_SNS", "TCPP_EN", "MUX_SEL", "MUX_OE_N", "VCONN1_EN", "VCONN2_EN")
EXTRA_GLOBALS.update(f"PD{n}_{k}" for n in (1, 2) for k in SIGS)
# MCU-sheet-only nets drawn as global labels too, so they do not collide with the neighbouring ones on the symbol
EXTRA_GLOBALS.update(["LED_PWR", "LED_FAULT", "LED_HOST", "LED_C1", "LED_C1_PD", "LED_C2", "LED_C2_PD", "LED_A1",
                      "LED_A2", "I2C2_PU", "NRST", "SWDIO", "SWCLK"])

C100N = "100n/50V/X7R"

# LQFP48 (non-N, STM32G0B1CBT6) pin -> (port, net). DS13560 rev 6 table 12.
PINMAP = {
    1: ("PC13", "BB_INT_N"), 2: ("PC14", "HUB_RST_N"), 3: ("PC15", "BB_EN"),
    4: ("VBAT", "+3V3"), 5: ("VREF+", "+3V3"), 6: ("VDD/VDDA", "+3V3"), 7: ("VSS/VSSA", "GND"),
    8: ("PF0", "PD1_VCONN1_EN"), 9: ("PF1", "PD1_VCONN2_EN"), 10: ("PF2-NRST", "NRST"),
    11: ("PA0", "PD1_VBUS_SNS"), 12: ("PA1", "VIN_SENSE"), 13: ("PA2", "LED_A1"), 14: ("PA3", "PD2_MUX_OE_N"),
    15: ("PA4", "PD1_IMON"), 16: ("PA5", "USBA2_IMON"), 17: ("PA6", "PD2_VBUS_SNS"), 18: ("PA7", "USBA1_IMON"),
    19: ("PB0", "PD2_VCONN2_EN"), 20: ("PB1", "LED_C2"), 21: ("PB2", "LED_A2"),
    22: ("PB10", "PD2_IMON"), 23: ("PB11", "LED_C1_PD"), 24: ("PB12", "PD2_VCONN1_EN"),
    25: ("PB13", "PD2_TCPP_EN"), 26: ("PB14", "LED_C1"), 27: ("PB15", "PD1_CC2"), 28: ("PA8", "PD1_CC1"),
    29: ("PA9", "LED_HOST"), 30: ("PC6", "LED_C2_PD"), 31: ("PC7", "PD1_TCPP_EN"), 32: ("PA10", "PD1_MUX_OE_N"),
    33: ("PA11", "PD_FLG_N"), 34: ("PA12", "NC"), 35: ("PA13", "SWDIO"), 36: ("PA14-BOOT0", "SWCLK"),
    37: ("PA15", "I2C2_PU"), 38: ("PD0", "PD2_CC1"), 39: ("PD1", "NC"), 40: ("PD2", "PD2_CC2"),
    41: ("PD3", "LED_FAULT"), 42: ("PB3", "I2C2_SCL"), 43: ("PB4", "I2C2_SDA"), 44: ("PB5", "VBUS_HOST_DET"),
    45: ("PB6", "I2C1_SCL"), 46: ("PB7", "I2C1_SDA"), 47: ("PB8", "PD1_MUX_SEL"), 48: ("PB9", "PD2_MUX_SEL"),
}

GRN = dict(lcsc="C2289", mpn="KT-0603YG", mfr="Hubei KENTO", ds="https://www.lcsc.com/datasheet/C2289.pdf")
RED = dict(lcsc="C2286", mpn="KT-0603R", mfr="Hubei KENTO", ds="https://www.lcsc.com/datasheet/C2286.pdf")
YEL = dict(lcsc="C2287", mpn="KT-0603Y", mfr="Hubei KENTO", ds="https://www.lcsc.com/datasheet/C2287.pdf")
# ref, net, value, part, description
LEDS = [
    (202, "LED_FAULT", "FAULT red", RED, "Fault LED"),
    (203, "LED_HOST", "HOST green", GRN, "Computer port: device connected"),
    (204, "LED_C1", "C1 green", GRN, "USB-C PD port 1: device connected"),
    (205, "LED_C1_PD", "C1-PD yellow", YEL, "USB-C PD port 1: PD contract made"),
    (206, "LED_C2", "C2 green", GRN, "USB-C PD port 2: device connected"),
    (207, "LED_C2_PD", "C2-PD yellow", YEL, "USB-C PD port 2: PD contract made"),
    (208, "LED_A1", "A1 green", GRN, "USB-A port 1: device connected"),
    (209, "LED_A2", "A2 green", GRN, "USB-A port 2: device connected"),
]


def build():
    s = Sheet("mcu", "STM32G0B1: USB-PD controller, port control, status LEDs, SWD", paper="A3")

    # ------------------------------------------------------------- MCU
    s.box(84, 14, 204, 130, "STM32G0B1CBT6 (UCPD1 = port C1, UCPD2 = port C2)")
    s.part("U201", "MCU_ST_STM32G0:STM32G0B1CBTx", "Package_QFP:LQFP-48_7x7mm_P0.5mm", "STM32G0B1CBT6",
           at=(144, 74), nets={str(k): v[1] for k, v in PINMAP.items()}, lcsc="C2847904", mpn="STM32G0B1CBT6",
           mfr="STMicroelectronics", desc="Cortex-M0+ 128KB, 2x UCPD, LQFP48",
           ds="https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf")

    s.wire((144, 36), (144, 34), (146, 34), (146, 36))      # VBAT + VDD share one +3V3 symbol

    # ------------------------------------------------------------- supply + reset
    s.box(14, 14, 80, 64, "Decoupling (at the pins)")
    s.c("C201", "4u7/16V/X5R", "+3V3", "GND", at=(24, 31), pkg="0603")
    s.c("C202", C100N, "+3V3", "GND", at=(42, 31))
    s.c("C203", C100N, "+3V3", "GND", at=(60, 31))
    s.text(20, 40, "C201/C202: VDD/VDDA pin 6     C203: VBAT pin 4", size=1.27)
    s.c("C204", "1u/25V/X5R", "+3V3", "GND", at=(24, 50))
    s.c("C205", C100N, "+3V3", "GND", at=(42, 50))
    s.c("C206", C100N, "NRST", "GND", at=(70, 50))
    s.text(20, 59, "C204/C205: VREF+ pin 5          C206: NRST", size=1.27)

    # ------------------------------------------------------------- SWD / UART
    s.box(14, 66, 80, 132, "Programming: SWD (Cortex 10-pin) + UART TX pad")
    s.part("J201", "Connector:Conn_ARM_JTAG_SWD_10",
           "Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD", "SWD 2x5 1.27mm", at=(46, 90),
           nets={"1": "+3V3", "2": "SWDIO", "3": "GND", "4": "SWCLK", "5": "GND", "6": "NC", "7": "NC",
                 "8": "NC", "9": "GND", "10": "NRST"},
           lcsc="C4943297", mpn="KH-1.27PH180-2X5P-L7.2-SMT", mfr="Kinghelm", desc="2x5 1.27 mm SMD SWD header")
    s.part("TP201", "Connector:TestPoint", "TestPoint:TestPoint_Pad_D1.5mm", "UART TX", at=(34, 118),
           nets={"1": "LED_HOST"}, in_bom=False)
    s.part("TP202", "Connector:TestPoint", "TestPoint:TestPoint_Pad_D1.5mm", "GND", at=(58, 118),
           nets={"1": "GND"}, in_bom=False)
    s.text(16, 109, "TP201 = PA9 / USART1_TX (shared with the HOST LED)", size=1.27)

    # ------------------------------------------------------------- pull-ups
    s.box(14, 134, 150, 192, "Bus and interrupt pull-ups")
    s.r("R211", "2k2", "+3V3", "I2C1_SCL", at=(28, 154))
    s.r("R212", "2k2", "+3V3", "I2C1_SDA", at=(52, 154))
    s.r("R213", "10k", "I2C2_PU", "I2C2_SCL", at=(80, 154))
    s.r("R214", "10k", "I2C2_PU", "I2C2_SDA", at=(104, 154))
    s.r("R215", "10k", "+3V3", "BB_INT_N", at=(130, 154))
    s.r("R216", "10k", "+3V3", "PD_FLG_N", at=(142, 154))
    s.text(20, 178, "I2C1 (0x74/0x75 TPS55289, 0x34/0x35 TCPP03): 400 kHz\n"
                    "I2C2 = HUB2 SMBus (0x2D). Pull-ups come from a GPIO (I2C2_PU): a blank MCU leaves them floating,\n"
                    "so the USB5744 sees no 10k pull-ups and boots from straps instead of waiting in SMBus mode.",
           size=1.27)

    # ------------------------------------------------------------- LEDs
    s.box(208, 14, 304, 172, "Status LEDs (~2 mA)")
    # power LED: lit by hardware from +3V3
    s.r("R201", "680", "+3V3", "LED_PWR", at=(234, 28), rot=90)
    s.part("D201", "Device:LED", "LED_SMD:LED_0603_1608Metric", "PWR green", at=(262, 28), rot=180,
           nets={"2": "LED_PWR", "1": "GND"}, desc="Power LED, on whenever +3V3 is up", **GRN)
    for i, (num, net, val, part, desc) in enumerate(LEDS):
        y = 44 + 14 * i
        s.r(f"R{num}", "680", net, f"D{num}_A", at=(236, y), rot=90)
        s.part(f"D{num}", "Device:LED", "LED_SMD:LED_0603_1608Metric", val, at=(262, y), rot=180,
               nets={"2": f"D{num}_A", "1": "GND"}, desc=desc, **part)
    s.text(212, 156, "PWR: on with 3V3, even with blank flash.\nAll others: active high, off by default\n"
                     "(the ROM bootloader may light a few).", size=1.27)
    return [s]
