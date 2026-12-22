# Controller and indicators

U800 is the standard LQFP48 STM32G0B1CBT6. It uses the internal HSI16 for UCPD. The 3.3 V rail must stay within 3.135–3.465 V for source operation. All four dead-battery control inputs go to ground. Keep them as inputs. Configure both UCPD blocks for source operation and strobe both UCPD controls during initialization.

J800 accepts an unshrouded 1.27 mm Cortex SWD cable. Clip pin 7 before using a keyed plug. The square pad is pin 1. Power the target through the barrel input. The programmer should only sense VTref.

| Pin | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| SWD | VTref | PA13 | GND | PA14 | GND | NC | Key | NC | GND | NRST |

## PD mapping

| Port | UCPD | CC1 / CC2 | Enable / fault low | Select / OE low | VBUS / IBUS ADC | TPS / TCPP addresses |
|---|---|---|---|---|---|---|
| C1 | 2 | PD0 / PD2 | PB5 / PB6 | PA2 / PA3 | IN0 / IN1 | 0x74 / 0x34 |
| C2 | 1 | PA8 / PB15 | PC7 / PA11 | PB14 / PC6 | IN8 / IN9 | 0x75 / 0x35 |

Use I²C2 on PB10/PB11 (SCL/SDA, AF6). Each enable line controls both chips on its port. Read both fault sources. Keep the output switch open while initializing to 5 V. Set mux select high for CC1, low for CC2, then enable the mux. Gate the supply and VCONN according to the attachment state. Only apply higher voltages after the relevant PD request is accepted. VBUS divider gain is 1/8.5. The nominal current monitor gives 0.42 V/A. Allow ADC settling for the 8.82 kΩ divider source. Validate the hard-reset, detach, discharge and fault paths on hardware.

## Indicator behavior

| LEDs | Source | Meaning |
|---|---|---|
| D800 | +3V3 | Logic power |
| D801 | PB7 | MCU fault indication, including hub overcurrent and source faults |
| D802 | PB8 | Host VBUS present via buffered PB9 input |
| D803 / D808 | PA4 / PB13 | C1 / C2 attached per UCPD |
| D804 / D807 | PA5 / PB12 | Explicit PD contract active on C1 / C2 |
| D805 / D806 | PF1 / PB2 | USB data device connected to A1 / A2 |

All LED drives are active high. Only D800 operates independently of firmware. Host VBUS presence does not establish that a computer has enumerated the hub. A charge-only load without a USB link will not register on the A-port link indicators.

The second hub uses SMBus at 7-bit address 0x2D on I²C3 (PA7/PA6, SCL/SDA, AF9). Configure bit 3 of 0x411D for runtime access and send the 0xAA56 attach command with a trailing zero at boot. This hub waits for firmware before enumeration. Poll physical port 1 and 2 link states in 0x3100 (bits 3–2 and 5–4, L0–L2) and 0x65C0 / 0x69C0 (upper nibble, U0–U3). Debounce link transitions. Check overcurrent in 0x0900 and 0x0902. Validate CDP operation and indicator behavior in suspend and after reconnect. No firmware is included.

The pin assignment was checked against [ST DS13560](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf), figure 5 and tables 12–15 and 81. The register plan follows [Microchip AN1903](https://ww1.microchip.com/downloads/en/AppNotes/AN1903-Config-Options-for-USB5734-USB5744-USB5742.pdf), tables 1, 25–26, 46, 63, 114 and 119. Current sensing follows [ST DS13787](https://www.st.com/resource/en/datasheet/tcpp02-m18.pdf), sections 7.4–7.5.
