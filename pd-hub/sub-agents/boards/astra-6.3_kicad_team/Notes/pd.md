# Source channels C1 and C2

Each channel has its own [TPS55289](https://www.ti.com/lit/ds/symlink/tps55289.pdf) converter and [TCPP02-M18](https://www.st.com/resource/en/datasheet/tcpp02-m18.pdf) source protector. The STM32 UCPD peripherals terminate CC through these protectors. No firmware is included.

| Port | Converter | Protector | 7-bit I²C addresses in that order |
|---|---|---|---|
| C1 | U600 | U601 | 0x74, 0x34 |
| C2 | U700 | U701 | 0x75, 0x35 |

## Control and current paths

The 10 kΩ EN pull-downs hold both ICs off during reset. Bring EN high after the 5 V and 3.3 V rails settle. Enter normal TCPP mode before using CC. Keep the source gate open and the converter output disabled until a valid attachment. Present Rp from UCPD, use the inactive CC pin for VCONN when required, and verify safe VBUS voltage before enabling power. Select the 5 V rail first. Increase voltage only after negotiation. On detach, open the common-source MOSFET pair, discharge connector VBUS and VCONN through the protector and discharge the converter reservoir through the TPS. Monitor the ADC during transitions. The active-low fault net combines both interrupt outputs. Poll both status registers on each interrupt.

| Fixed PDO | Maximum | TPS REF example at internal feedback ratio 0.0564 | Nominal voltage ADC input | Calculated peak inductor current |
|---|---:|---|---:|---:|
| 5 V | 3 A | 0x1A4 | 0.588 V | 4.05 A |
| 9 V | 3 A | 0x334 | 1.059 V | 4.50 A |
| 15 V | 3 A | 0x58C | 1.765 V | 4.50 A |
| 20 V | 2.25 A | 0x780 | 2.353 V | 3.14 A |

- REF examples follow TI tables 7-4 and 7-8. Write the low byte first. Compensate measured path loss within the permitted VBUS window. Advertise no higher current than the table.
- R602/R702 provide 10 mΩ per converter. The TPS limit step is 50 mA nominal. Program the limit for each contract with tolerance margin and verify actual thresholds including trace resistance. R604/R704 provide independent fast TCPP trips at 4.2 A typical and current readings around 0.42 V/A. VBUS sense uses 75 kΩ over 10 kΩ.
- Each pair of 10 mΩ shunts dissipates 180 mW total at 3 A. The two [AO4884](https://jlcpcb.com/partdetail/JSMSEMI-AO4884/C49022727) channels add up to 180 mW at the 25 °C, 4.5 V gate-drive specification. These four elements alone can drop 120 mV at 3 A.
- Peak current estimates use ideal continuous buck operation at 24 V, 400 kHz, 4.7 µH. Maximum nominal RMS current is 3.13 A rounded up. The [HCM0703-4R7-R](https://jlcpcb.com/partdetail/EATONELECTRIC-HCM0703_4R7R/C427309) ratings are 5.5 A RMS and 10 A saturation. At 40 mΩ DCR winding loss approaches 0.39 W before heating. Both 45 W channels can operate independently. Sustained simultaneous operation requires bench verification.

## Release checks

Check current-sense pickup accuracy, loaded connector voltage, hot spots and transients on real hardware. Validate MLCC capacitance under DC bias, loop response with the 8.2 kΩ / 33 nF / 33 pF network, OCP, inrush and discharge timing. Each 5 V external converter bias feed needs 100 mA capacity. VCONN is intended for low-power cable markers. The TCPP has a typical 47 mA sustained trip.

The [ST data sheet](https://www.st.com/resource/en/datasheet/tcpp02-m18.pdf) specifies operation at 20 V with 4.5–5.5 V gate-to-source drive in table 6, while table 2 lists a 24 V absolute maximum for GATE. Obtain ST clarification of the gate reference before releasing 20 V operation. The [ST source reference](https://www.st.com/resource/en/user_manual/um2973-getting-started-with-the-xnucleosrc1m1-usb-typec-power-delivery-source-expansion-board-based-on-TCPP2m18-for-stm32-nucleo-stmicroelectronics.pdf) informed the 330 pF CC capacitors, 2.2 µF port capacitance and [VBUS TVS](https://www.st.com/resource/en/datasheet/esda25p35-1u1m.pdf). Check ESD and hot-plug clamp waveforms. Source both [TCPP02-M18](https://jlcpcb.com/partdetail/C3662929) protectors separately if JLCPCB inventory remains unavailable. [DigiKey cut tape 497-TCPP02-M18CT-ND](https://www.digikey.com/en/products/detail/stmicroelectronics/TCPP02-M18/15295957) is one alternative.
