# Power checks

## Input and protection

Use a regulated, current-limited 24 V, 6 A supply. The [PJ-063BH](https://www.sameskydevices.com/product/resource/pj-063bh.pdf) takes a 5.5 × 2.5 mm centre-positive plug with adequate current rating. The jack is rated for 8 A at 24 V. Its through-hole pattern matches KiCad's PJ-063AH. D100 handles input transients. Q100 and Q101 provide reverse-polarity blocking under [TPS26630](https://www.ti.com/lit/ds/symlink/tps2663.pdf) control. D101 limits negative excursions after the eFuse.

- R100–R102 set nominal turn-on and overvoltage thresholds of 22.0 V and 27.0 V. C101 sets an approximately 11 ms input ramp at 24 V. The eFuse has a 6 A nominal auto-retry limit, with a 5.58 A data-sheet minimum before resistor tolerance.
- R104/R105 set the power-good threshold to 22.1 V. This enables the [LMR51450](https://www.ti.com/lit/ds/symlink/lmr51450.pdf) at 500 kHz. R107/R108 set 5.127 V to offset downstream loss. Applying ±1.5% regulation and ±0.1% divider tolerance gives an estimated 5.041–5.212 V before ripple, thermal drift and transients. TI lists 1.5% as a typical system characteristic in section 7.5. Hardware qualification must establish actual limits.
- L101 gives about 1.72 A peak-to-peak ripple at 24 V. At a 5 A load its calculated nominal peak is 5.86 A against 10.1 A saturation. Check effective capacitance after DC bias, current-limit margin at inductance tolerance and loop stability.
- U102 and U103 are [TPS563201](https://www.ti.com/lit/ds/symlink/tps563201.pdf) bucks. The 1.2 V regulator starts from the 5 V rise. R114/C121 delay the 3.3 V enable by several milliseconds. Scope both rails on cold start and rapid power cycling to verify USB5744 sequencing.
- Each USB-A output has a [TPS25221](https://www.ti.com/lit/ds/symlink/tps25221.pdf) high-side switch rated for 2 A continuous. Table 3 gives a 1.626–1.907 A limiting range with 30.9 kΩ. Its active-low open-drain fault feeds the USB5744's combined control pin through 100 Ω. Each connector gets a 150 µF reservoir, a ceramic bypass and a [5.5 V ESD clamp](https://www.ti.com/lit/ds/symlink/tpd1e05u06.pdf). Allow 5.7 mm component height plus clearance underneath the USB-A sockets.

## Simultaneous-load estimate

The two Type-C ports require at most 90 W together and the two Type-A ports require 15 W. The 5 V rail budget includes 3.00 A for Type-A, 0.40 A for the 1.2 V converter, 0.32 A for the 3.3 V converter, 0.50 A for the card reader and card, 0.02 A for the host interface, 0.20 A for PD converter bias and 0.10 A for the two VCONN paths. These are design allowances. The total is 4.54 A of the available 5 A.

Using 90% conversion efficiency for each 24 V converter path and 4 W for input, distribution and PD output path losses gives (90 + 5.127 × 4.54) / 0.90 + 4 ≈ 130 W, or 5.41 A at the jack. The 144 W supply has about 14 W nominal headroom. The eFuse's low current-limit corner leaves much less margin. Confirm operation under load at the actual jack voltage and measure case temperatures in the intended enclosure.

## Copper screening

A resistive mesh of the filled layout used 0.05 mm cells, 60 °C copper, 35 µm outer layers, 15.2 µm inner layers and an assumed 20 µm via plating thickness. Current entered at the supply pads. Multiple load pads shared current equally. The estimates below omit ground return, contacts and component losses.

| Path | Load | Estimated positive copper drop |
|---|---:|---:|
| 24 V protected rail to C1 / C2 converters | 2.15 A each, plus 1.12 A to U101 | 24 / 109 mV |
| 5 V sense point to A1 / A2 switch inputs | 4.54 A combined rail load | 27 / 48 mV |
| USB-A switch outputs to receptacles | 1.5 A each | 7 / 7 mV |
| 1.2 V sense point to U200 / U250 | 0.69 A each | 5 / 6 mV |
| 3.3 V sense point to U200 / U250 | 0.093 A each, plus 0.16 A logic | 12 / 23 mV |
| C1 / C2 converters to receptacles | 3 A each | 60 / 53 mV |

With the 70 mΩ typical Type-A switch resistance, nominal loaded A1/A2 voltages are approximately 4.99/4.97 V before return and contact drops. At 122 mΩ switch resistance and minimum rail voltage the A2 margin above 4.75 V is only about 53 mV. The mesh indicates individual vias near the Type-C receptacles may carry close to 3 A. Verify loaded voltage, connector and via heating, ground drop, OCP, inrush, ripple and hot plug with both 45 W ports and both 1.5 A ports operating. No physical load, compliance or thermal tests have been performed.
