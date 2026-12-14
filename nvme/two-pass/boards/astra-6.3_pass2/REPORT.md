# NVMe bridge layout

All 58 parts are on top, clear of the SSD keepout. The circuit, footprints, outline, four layers and locked positions are unchanged. PCIe data and clock run directly from U1 to J2 on top without vias. All nine socket power contacts connect to the 3.3 V bus.

## Second-pass findings and changes

- CC1 cut the ground reference under USB RX1. I rerouted CC1 within J1’s pin field, reshaped the power pours and added ground stitching. After refill, USB and PCIe traces had ground beneath their sampled centerlines and edges outside transitions. Some SPI traces still cross mixed power and control regions.
- C10’s supply pad was 5.43 mm from U1 pin 20. It now connects directly with 1.31 mm of top copper. I also shortened C11’s supply connection and moved a ground drill away from C16.
- I removed overlapping tracks at U6, widened the USB 2.0 bends and repositioned coupling capacitors. Drawn length mismatch is below 0.001 mm per SuperSpeed and PCIe pair, including the clock. Component and via delays remain unverified.
- I reinforced VBUS through J1’s shield pin field, extended inner 3.3 V copper to J2 and added buck return vias. A 0.05 mm grid model of the filled copper estimated maximum supply drops of 13.4 mV from J1 to U2 at 2.5 A input and 13.1 mV from L2 to J2 at 3 A. It assumes room temperature, equal contact sharing and 20 µm via plating, excluding contacts, returns and heating.

## Final checks

The finished-board referee passed. Same-rules DRC reported zero violations and zero unconnected items, with nothing filtered. KiCad DRC after refill also passed. I checked drill clearance from SMD pads and moved silkscreen clear of holes.

## Remaining risks

Confirm 90 Ω USB and 85 Ω PCIe geometry with the fabricator. TX2 retains three vias per leg and USB 2.0 still detours through U4. Test ESD, both USB orientations at 10 Gb/s and PCIe Gen 3 stability.

A 3 A SSD consumes U2’s entire rating before other loads. Verify startup, transient droop and sustained temperature on a 5 V, 3 A source. Review stencil windowing for U1’s solid exposed-pad paste aperture.
