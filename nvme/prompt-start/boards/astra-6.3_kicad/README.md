# Kestrel A1 · USB-C to 2280 NVMe

Open [Kestrel.kicad_pro](Kestrel.kicad_pro) in KiCad 10. Keep the local library tables, Kestrel.pretty, Kestrel.kicad_sym and Models together. [Kestrel.pdf](Kestrel.pdf) is the printable schematic. [Review.pdf](Review.pdf) summarizes design checks and outstanding validation.

**Engineering prototype.** The source must advertise 5 V at 3 A. U4 provides a controlled ramp. It does not enforce the port's advertised current or negotiate PD. Budget 3 A across the whole 3.3 V rail. Confirm the JMS583 revision, boot configuration and SPI image with JMicron before ordering. No firmware is distributed. The interface speeds, current capability and enclosure fit require bench testing.

## Fabrication

Use the Gerber and drill archive for the board and [BOM.csv](BOM.csv) plus [positions](Assembly/Positions.csv) for assembly. A two-page [placement drawing](Assembly/Placement.pdf) identifies all 57 fitted electronics. H1 is a separate mechanical kit. The connector and bridge models in Models are approximate envelopes. The drawings govern fit.

- Order JLC04161H-7628, nominal 1.6 mm thickness, four layers, ENIG, 1 oz outside and 0.5 oz inside. Use the profile centerline for 110 × 28 mm. The Gerber job file includes the profile pen width in its bounding box.
- **Select epoxy-filled and copper-capped vias in pad (POFV)** for the 0.20 mm via drills. Leave the four plated slots, the 2.2 mm plated mounting hole and both locating holes open.
- Route F.Cu over In1.Cu ground. In2.Cu distributes power with a local ground region beneath the bottom USB pairs. Confirm impedance with the fabricator before releasing artwork. Do not globally resize the short pad escapes.
- Mount the SSD flush in J2. Use a nominal 2.5 mm spacer, M2 pan-head screw, washer and nut at H1. Check fit with the actual SSD.

## Evidence

[ERC](Checks/ERC.txt), [DRC and parity](Checks/DRC-and-parity.txt), [drill report](Checks/Drills.txt), [net and export checks](Checks/Verification.txt) and [length measurements](Checks/Pair-lengths.csv) belong to this revision. The impedance script uses Python, NumPy and SciPy. Its idealized straight pair model omits connectors, pad and via transitions, etch profile, dispersion and neighboring signals. The one-page review links to the design references.

Footprints adapted from [KiCad libraries](https://www.kicad.org/libraries/license/) retain the KiCad library license and design exception. Local changes include the TE locating hole, dense passives, assembly graphics and model references. The bridge symbol and land pattern follow JMicron PDS-17001 rev. 2.1.
