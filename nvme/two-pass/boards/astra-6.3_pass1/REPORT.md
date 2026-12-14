# NVMe bridge layout

All 58 parts are on top, clear of the SSD keepout. The circuit, footprints, outline, four layers and locked positions are unchanged.

PCIe data and reference clock run directly from U1 to J2 on the top layer without vias. USB SuperSpeed uses both outer layers and flow-through ESD protection. Maximum within-pair trace length differences were 0.019 mm for SuperSpeed and 0.042 mm for PCIe including the clock, excluding components and via barrels. Both conductors of each pair have equal via counts.

Two VBUS feeds supply the buck. A broad bottom-layer 3.3 V pour with inner-layer reinforcement feeds all nine socket power pins. A room-temperature copper model estimated up to 14.5 mV drop from J1 to U2 at 2.5 A total input and 13.7 mV from L2 to J2 at 3 A. This assumes equal contact sharing and excludes contact resistance, return drop and heating.

## Checks

The finished-board referee passed. Same-rules DRC found zero violations and zero unconnected items, with nothing filtered. KiCad DRC after zone refill also passed.

## Before ordering and bring-up

Confirm 90 Ω USB and 85 Ω PCIe differential impedance with the fabricator. Check TX2’s three vias per conductor and the short CC1 crossing beneath RX1. Test both USB orientations at 10 Gb/s and PCIe Gen 3 link stability.

A 3 A SSD load consumes U2’s full rating before other 3.3 V loads. Verify startup, transient droop and sustained temperature with a 5 V, 3 A source.
