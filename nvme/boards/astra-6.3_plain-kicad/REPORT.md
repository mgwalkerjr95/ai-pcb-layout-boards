# USB-C to NVMe layout

All 58 parts are on top, clear of the SSD keepout. J1, J2 and H1 remain locked in place. Assembly references are on F.Fab. Silkscreen marks pin 1, LED polarity and SSD insertion direction.

In1 is a dedicated ground plane. In2 carries local supply pours and ground. Wide copper on multiple layers feeds all nine M.2 supply contacts from L2. PCIe data and clock stay on top without vias. USB SuperSpeed routes through U5 and U6 with equal via counts within each pair.

## Checks on the saved board

- The finished referee passed. Same-rules DRC found **0 violations and 0 unconnected items**. KiCad's schematic comparison found no footprint errors.
- Maximum within-pair track length differences were 0.134 mm for SuperSpeed and 0.124 mm for PCIe, summing both sides of series capacitors and excluding packages and via barrels.
- A 20 °C DC estimate of the filled positive supply copper gave 10–11 mV drop from L2 to J2 at 3 A shared equally across nine contacts. This excludes connector resistance, ground return and heating.

## Before production

Confirm 90 Ω USB and 85 Ω PCIe differential impedance with the fabricator. Test 10 Gb/s in both plug orientations, especially TX2 with three vias per leg. With a 3 A-capable USB-C source, measure socket voltage, ripple and regulator temperature during sustained SSD load and load steps. The 3 A regulator also supplies onboard loads, leaving little current margin.
