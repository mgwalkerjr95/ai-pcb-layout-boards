# Quay A fabrication and assembly

**Prototype.** The manufacturing archive is [Quay-A-Gerbers.zip](Quay-A-Gerbers.zip). It contains eleven Gerbers, the job file, and separate plated and non-plated metric Excellon files. These files share the KiCad absolute origin. Do not scale or independently recenter layers. Use the closed profile centerline for the finished outline. The Gerber job dimensions reflect that centerline and its outer pad spacing reflects the project rule.

| Order parameter | Specification |
|---|---|
| Outline | 100 × 80 mm, routed perimeter. Four Ø3.2 mm NPTH at (4, 4), (96, 4), (4, 76), (96, 76) mm from the top left. |
| Stack | JLC04161H-7628, nominal 1.6 mm, four layers, 1 oz outer and 0.5 oz inner. |
| Copper order | F.Cu signals and power, In1.Cu GND, In2.Cu GND with power domains and local routing, B.Cu signals and power. |
| Finish | ENIG, black mask, white legend, both sides assembled. |
| Via process | **Resin fill, planarize and copper cap all vias** (IPC-4761 Type VII). This includes 433 via centers in surface lands. Open or merely tented via-in-pad holes risk solder loss. Keep connector, header and mounting holes open. |
| Drilling | 868 through vias, 0.15 / 0.18 / 0.20 mm tools. 47 component PTH including 24 plated slots. Seven NPTH. [Drill report](checks/drill-report.txt) and [fill schedule](checks/Via-fill.csv). |
| Impedance | Specify 90 Ω differential, target ±10%, outer microstrip over the adjacent GND. Nominal 0.245 mm tracks and 0.155 mm gap. Maintain 0.400 mm center spacing. Agree any etch correction before release and request a TDR coupon. |

Use JLCPCB's [four-layer stack](https://jlcpcb.com/features/4-layer-pcb), [capability table](https://jlcpcb.com/capabilities/pcb-capabilities), [controlled impedance service](https://jlcpcb.com/impedance) and [via-in-pad process](https://jlcpcb.com/blog/via-in-pad-pcb). The small drills and filled vias can add cost. The CAD checks do not replace the fabricator's CAM and assembly review.

## Checked geometry

| Feature | Millimeters |
|---|---:|
| Minimum line and design clearance | 0.100 / 0.100 |
| Minimum SMD copper land width and pad gap | 0.250 / 0.150 |
| Minimum via diameter and annular ring | 0.350 / 0.100 |
| Minimum component PTH annular ring | 0.250 |
| Minimum drill separations, via–via / via–component / component–component | 0.250 / 0.465 / 0.882 |
| Via hole, PTH and NPTH to unrelated copper, minimum | 0.200 / 0.355 / 0.200 |
| Copper-to-edge design minimum | 0.300 |

The solder mask openings follow the lands. Paste is windowed on large exposed pads and reduced on fine-pitch leads. Inspect the connector seating planes, slot tolerances, jack fit, QFN stencil apertures and the back-side components with the assembler. See [front](build/Assembly/Front.pdf) and [rear](build/Assembly/Back.pdf) placement drawings, [copper plots](build/Copper.pdf) and a [bare-board preview](build/Bare-board.png). The libraries contain 2D land patterns. Enclosure and component-height clearance have not been checked in 3D.

## Procurement and assembly

[BOM.csv](BOM.csv) groups the 314 fitted parts into 72 order codes and links each part page. Its 18 December 2026 snapshot uses the public JLCPCB listing's available-to-presell number, with overseas counts displayed separately. These are indications only. Confirm inventory, pricing, minimum orders, feeder attrition and consignment with the assembler. [Stock-exceptions.csv](Stock-exceptions.csv) includes zero quantity and low quantity below five boards.

- The [J1 barrel jack](https://jlcpcb.com/partdetail/C19842569), [U12 regulator](https://jlcpcb.com/partdetail/C780769) and [U15/U16 port protectors](https://jlcpcb.com/partdetail/C3662929) showed zero local availability. Plan sourcing or consignment for those four placements.
- [J3/J4](https://jlcpcb.com/partdetail/C3197928) showed nine available. [Molex](https://www.molex.com/en-us/products/part-detail/0483930003) marks the connector as not recommended for new designs. Confirm supply before scaling.
- [Assembly BOM](build/Assembly/JLC-BOM.csv) and [positions](build/Assembly/positions.csv) are starting files for assembly. KiCad gives millimeters from the lower-left board origin, +Y up. Rotation is KiCad's footprint rotation. J1's datum is 1 mm beyond the rear edge. Check orientation and library centroid offsets, the USB-C shell slots and the through-hole insertion steps in the assembler's preview. H1–H4 are board holes. Fasteners, cable, adapter and enclosure are outside the BOM.
