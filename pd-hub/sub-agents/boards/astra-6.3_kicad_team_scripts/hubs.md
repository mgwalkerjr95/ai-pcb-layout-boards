# USB fabric and SD interface

| Physical port | U200 first tier | U250 second tier |
|---|---|---|
| Upstream | Computer via U400 | U200 P3 |
| 1 | Disabled | A1 via U104 for power |
| 2 | C1 via U500 | A2 via U105 for power |
| 3 | U250, with CAS_DET from PRT_CTL3 | C2 via U510 |
| 4 | U300 SD bridge via U301 for power | Disabled |

The SD reader and all four outputs share the 5 Gb/s upstream capacity. Each link has its own USB 2.0 path. CAS and SDU signal names use the first hub as the reference for transmit and receive. Each onboard SuperSpeed transmitter has a pair of 100 nF series capacitors. Both disabled ports use 3.3 V straps on both D lines. Intentional SuperSpeed polarity swaps rely on automatic detection during link training, as described in [Microchip DS00002970C](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DesignChecklist/USB5744-Hardware-Design-Checklist-DS00002970.pdf). The optional 330 nF external RX coupling is omitted.

U200 boots from internal defaults. Its non-removable strap leaves the embedded ports marked removable. For a production compound device, set both internal paths as fixed in the USB 2.0 and USB 3 descriptors using Microchip configuration tools, taking the disabled port into account. Confirm these descriptors on a sample before committing OTP.

U250 uses 10 kΩ to ground at CFG_BC_EN for BC1.2 on physical ports 1 and 2. Its 10 kΩ SMBus pull-ups select host configuration. Firmware must release the hub with the SMBus attach command and maintain runtime access for indicator polling. Check CDP handshakes with an active upstream host, including dual 1.5 A loading. PRT_CTL combines active-high switch enable and active-low overcurrent feedback. The STM32 manages Type-C output power and faults separately, so USB host port-power commands cannot remove PD power.

The QFN32 reader uses its internal regulators and ROM. SD_3V3 and SD_1V2 are local to this IC. U301 switches its 5 V supply, and U300 pin 26 sources the card. Bias resistors track VUHSI. The socket's CD switch closes to contact 3 with a card present, and WP closes to shell ground when unlocked. Keep the central sliding area free of exposed copper. J300 was listed out of stock under C5872100. The [Kyocera part is also listed by DigiKey](https://www.digikey.com/en/products/detail/kyocera-avx/145638009211859/869587).

## Review

The integrated pin-map check traced both USB data rates for all seven links to their respective muxes, direct sockets or internal receivers. It checked the TX capacitors, inter-tier directions, combined control paths, CDP strap and SD pin assignments. It did not evaluate PCB signal integrity. On hardware, verify rail sequencing, 25 MHz oscillation and loading, SD insertion and write protection, UHS transitions, and both Type-C orientations. The 18 pF crystal capacitors assume about 3 pF effective stray capacitance for the selected 12 pF load. Confirm core current and temperature under concurrent traffic. Microchip lists typical four-port SS/HS consumption per hub of 688 mA at 1.2 V and 93 mA at 3.3 V.

The pin maps and settings follow [Microchip DS00001855M](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/USB5744-Data-Sheet-DS00001855.pdf), sections 3, 8, 10 and 11, [AN1903](https://ww1.microchip.com/downloads/en/AppNotes/AN1903-Config-Options-for-USB5734-USB5744-USB5742.pdf), [Genesys Logic GL3224](https://datasheet.lcsc.com/datasheet/pdf/5c4f88684f5251afc47f0c71b7afbb47.pdf), tables 3.2 and 8.1, [TI TPS2051C](https://www.ti.com/lit/ds/symlink/tps2051c.pdf) and [Kyocera 5638](https://ele.kyocera.com/assets/products/connector/5638.pdf), page 1.
