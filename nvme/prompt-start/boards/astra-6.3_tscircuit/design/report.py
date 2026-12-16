"""Review record for revision A1. Update after any changes to the circuit."""

from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit

c = Canvas("output/Checks.pdf", pagesize=(612, 792))
c.setTitle("NVMe 2280 / A1 review record")
ink = "#122D44"
sea = "#006B68"
gray = "#354F60"
gold = "#97440F"


def text(x, y, t, sz=9.8, col=gray, b=False):
    c.setFont("Helvetica-Bold" if b else "Helvetica", sz)
    c.setFillColor(HexColor(col))
    c.drawString(x, 792 - y, t)


def block(y, head, t):
    text(34, y, head, 11.8, sea, True)
    lines = simpleSplit(t, "Helvetica", 9.8, 540)
    for j, line in enumerate(lines):
        text(34, y + 16 + 13.2 * j, line)
    return y + 16 + 13.2 * len(lines) + 16


c.setFillColor(HexColor(ink))
c.rect(0, 700, 612, 92, fill=1, stroke=0)
text(
    34,
    27,
    "A1     /     DESIGN REVIEW                                     USB-C    +    M.2 2280    /    PCIe Gen3 x2",
    10,
    "#A3DAD5",
    True,
)
text(34, 64, "NVMe adapter   |   Check record", 23, "#FFFFFF", True)
text(
    34,
    116,
    "Prototype only. Fabrication and hardware qualification are pending.",
    12,
    gold,
    True,
)
y = block(
    145,
    "01    Connectivity and artwork",
    "The linked tscircuit 0.0.3366 design passes netlist, placement DRC, routing DRC, shorts and trace-style checks. Verified 279 electrical pads, 244 routed paths and 136 vias. Independent copper unions found 93 expected groups including 42 isolated contacts, with no splits or cross-net shorts. Gerber readback matched all four copper layers within 0.001 mm² per layer. All 152 plated and 5 unplated drill locations and diameters matched. Paste stays inside mask openings. Silk clears the openings.",
)
y = block(
    y,
    "02    Board and assembly",
    "110 × 28 mm, nominal 1.6 mm JLC04161H-7628. L1 carries PCIe over L2 ground. A short CC1 escape uses L2 under J1. L3 distributes 5 V, 3.3 V and 1 V. L4 carries the USB crossover and buck circuit. The 2280 screw centre is 78.25 mm from the socket peg line. Check the 2.30 mm hole, spacer height, SSD underside and plug overhang against samples. The checker lacks 55 courtyards and flags passive crystal Y1 for having no power input. C10, C15 and C22 retain their hand-routed orientations after three rotation suggestions.",
)
y = block(
    y,
    "03    Channel estimates",
    "Both lanes and REFCLK stay on L1. USB TX2 and RX1 each change layer once per conductor. The largest planar P/N mismatch is 0.0994 mm across nine pairs, excluding packages, barrels and capacitor bodies. Approximate uniform-section differential impedances are 86 ohms for PCIe data, 89 for USB and 98 for REFCLK. The 2D model assumes 210 µm dielectric, Er 4.5, 35 µm copper and solder mask. Confirm controlled impedance with JLCPCB and test both plug orientations, link training and eye margins at speed.",
)
y = block(
    y,
    "04    Power and startup",
    "Use a 5 V source advertising 3 A. No PD negotiation or hardware current-advertisement interlock is fitted. The 3 A limit includes all 3.3 V loads. A 33.2 k / 10 k divider gives 3.318 V nominal. At 90% efficiency, 9.95 W takes 2.21 A at 5 V before the bridge's separate 1 V supply. A 20 °C sheet model estimates 33 mV on VBUS at 2.4 A and 5 mV on V3V3 at 3 A, excluding vias, connectors, returns and outer traces. Verify DC bias, load steps, temperature, 4.5 V minimum input, rail sequencing and the 120 to 500 ms reset interval.",
)
y = block(
    y,
    "05    Before fabrication",
    "J1 is obsolete. Secure the exact receptacle or revalidate the land pattern. Confirm the JMS583 revision, straps, SPI flash and vendor firmware. No firmware is supplied. Check hot-plug inrush from 11.2 µF nominal VBUS capacitance and assess external ESD protection. No external TVS array is fitted. Obtain fabricator DFM approval before ordering. No physical prototype, compliance test or 10 Gb/s throughput measurement was performed.",
)
y = block(
    y,
    "06    Reproducibility",
    "Use the supplied build script. The initial TSX export leaves low-level copper paths without source-net IDs and reports contacts as errors. The linking step assigns the IDs, adds the plane regions and checks every route and land against the source. The check results above apply to output/adapter.circuit.json. The separate routing-difficulty estimate did not finish. The layout is hand-routed.",
)
print("Report text ends at", y)
assert y < 743
for x, label, url in [
    (
        34,
        "JMicron PDS-17001",
        "https://snapeda.s3.amazonaws.com/datasheets/2115-PDS-17001_JMS583_Datasheet_%28Rev._2.1%29_20190716.pdf",
    ),
    (144, "TI TPS563201", "https://www.ti.com/lit/ds/symlink/tps563201.pdf"),
    (224, "TI TPS3839", "https://www.ti.com/lit/ds/symlink/tps3839.pdf"),
    (299, "JLCPCB stackup", "https://jlcpcb.com/features/4-layer-pcb"),
    (393, "TE socket", "https://www.te.com/en/product-1-2199230-6.html"),
    (
        464,
        "J1 lifecycle",
        "https://www.digikey.com/en/products/detail/amphenol-cs-commercial-products/12401548E4-2A/5318158",
    ),
]:
    text(x, 762, label, 9, sea, True)
    c.linkURL(url, (x, 26, x + 75, 40))
c.save()
