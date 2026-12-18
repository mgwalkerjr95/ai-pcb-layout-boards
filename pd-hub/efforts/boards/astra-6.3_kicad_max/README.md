# Quay A · 105 W USB-C PD hub

Start with the [one-page review](Report.pdf) and [fabrication requirements](Fabrication.md). This is a routed engineering prototype. It needs firmware and bench validation. The order calls for controlled impedance and resin-filled, copper-capped vias.

| Item | File |
|---|---|
| KiCad 10 project and local libraries | [Quay.kicad_pro](Quay/Quay.kicad_pro) |
| 11-sheet schematic | [KiCad](Quay/Quay.kicad_sch) · [PDF](Quay/Quay.pdf) |
| Layout | [KiCad PCB](Quay/Quay.kicad_pcb) · [Copper layers](build/Copper.pdf) · [Bare board](build/Bare-board.png) |
| Fabrication files | [Gerber and drill ZIP](Quay-A-Gerbers.zip) · [Individual files](build/Gerbers/) |
| Parts | [BOM](BOM.csv) · [Stock exceptions](Stock-exceptions.csv) |
| Assembly | [Drawings and placement files](build/Assembly/) |
| Design and test details | [Power, controls and test plan](Engineering.md) · [Checks](checks/Verification.txt) |

Keep the files in the Quay directory together so that KiCad can resolve subsheets, rules and libraries. The Gerber ZIP is for bare-board fabrication. The complete package also includes the project and assembly documentation.
