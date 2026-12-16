from layout import *
from pathlib import Path
from collections import defaultdict
from shapely.geometry import LineString
import csv

d = Path("output")


def table(f, h, rows):
    with (d / (f + ".csv")).open("w", newline="", encoding="utf-8-sig") as fd:
        w = csv.writer(fd)
        w.writerow(h.split("|"))
        w.writerows(rows)


values = {
    "U1": (
        "JMicron",
        "JMS583",
        "QFN64 8x8, 0.4 pitch. Confirm mask revision, straps and firmware with distributor.",
    ),
    "U2": ("TI", "TPS563201DDCR", "DDC, 3 A synchronous step-down"),
    "U3": (
        "Winbond",
        "W25X40CLSSIG",
        "4 Mbit 3.3 V SPI NOR. Check sourcing and approved image before fitting.",
    ),
    "U4": ("TI", "TPS3839K33DBZR", "2.93 V threshold, active low, push-pull"),
    "J1": (
        "Amphenol",
        "12401548E4#2A",
        "24-pin hybrid USB 3.2 Gen 2. Obsolete. Secure stock or requalify replacement first.",
    ),
    "J2": ("TE Connectivity", "1-2199230-6", "Key M, 4.2 mm body, 67 contacts"),
    "L1": ("Coilcraft", "XAL5030-222MEC", "2.2 uH shielded, 9.2 A Isat typical"),
    "L2": ("Coilcraft", "XAL4030-472MEC", "4.7 uH shielded, 4.6 A Isat typical"),
    "Y1": (
        "Epson",
        "TSX-3225 25.0000MF10Z-C0",
        "25 MHz, 10 pF load, 40 ohm ESR. Confirm ordering suffix and load trim.",
    ),
}
caps = {
    ("100nF", "0402"): ("GRM155R71C104KA88D", "16 V X7R 10%"),
    ("220nF", "0402"): ("GRM155R61A224KE19D", "10 V X5R 10%"),
    ("1uF", "0402"): ("GRM155R61A105KE15D", "10 V X5R 10%"),
    ("4.7uF", "0603"): ("GRM188R61A475KE15D", "10 V X5R 10%"),
    ("10uF", "0805"): ("GRM21BR61A106KE19L", "10 V X5R 10%"),
    ("22uF", "1206"): (
        "GRM31CR61A226KE15L",
        "10 V X5R 10%. Verify effective capacitance under bias.",
    ),
    ("15pF", "0402"): ("GRM1555C1H150JA01D", "50 V C0G 5%"),
    ("100nF", "0603"): ("GRM188R71C104KA01D", "16 V X7R 10%"),
}
groups = defaultdict(list)
for r, p in parts.items():
    v = p["value"]
    pkg = p["package"].replace("0402H", "0402")
    if r.startswith("C"):
        m, attr = caps[v, pkg]
        data = ("Murata", m, attr)
    elif r.startswith("R"):
        data = ("Yageo", "RC0402FR-07" + v.upper() + "L", "1% thick film")
    else:
        data = values[r]
    groups[(*data, v, pkg)].append(r)
bom = []
for (vendor, m, notes, v, pkg), rs in groups.items():
    rs = sorted(rs, key=lambda x: int(x[1:]))
    bom.append([", ".join(rs), len(rs), v, pkg, vendor, m, notes])
bom.sort(key=lambda b: "UJYLRC".index(b[0][0]))
assert sum(b[1] for b in bom) == len(parts)
bom += [
    [
        "H1",
        1,
        "M2 spacer + fastener kit",
        "2.30 mm NPTH",
        "Mechanical",
        "Select to enclosure",
        "Nominal 2.48 mm card seating plane. Verify spacer, screw length and insulation before procurement.",
    ]
]
table(
    "Parts",
    "References|Qty|Value or type|Package|Manufacturer|Candidate part number|Selection notes",
    bom,
)
table(
    "Pin-map",
    "Reference|Pad|Function|Net|X from left (mm)|Y from top (mm)|Face",
    [
        (
            p["key"].split(".")[0],
            p["pin"],
            p["label"],
            p["net"] or "NC",
            p["x"],
            p["y"],
            "Both" if p["drill"] else p["side"],
        )
        for p in pins.values()
    ],
)


def pair(n):
    return {
        "T1": ["T1", "TX1"],
        "T2": ["T2", "TX2"],
        "PT0": ["PT0", "PET0"],
        "PT1": ["PT1", "PET1"],
    }.get(n, [n])


rows = []
for n, desc in [
    ("T1", "USB TX1"),
    ("RX1", "USB RX1"),
    ("T2", "USB TX2"),
    ("RX2", "USB RX2"),
    ("PT0", "PCIe TX0"),
    ("PER0", "PCIe RX0"),
    ("PT1", "PCIe TX1"),
    ("PER1", "PCIe RX1"),
    ("CLK", "REFCLK"),
]:
    vals = []
    counts = []
    for end in "PN":
        ns = [e + end for e in pair(n)]
        vals.append(
            sum(LineString(a["points"]).length for a in lines if a["net"] in ns)
        )
        counts.append(sum(v["net"] in ns for v in vias))
    rows.append(
        [desc, *[round(t, 4) for t in vals], round(abs(vals[0] - vals[1]), 4), *counts]
    )
table("Pairs", "Pair|P planar mm|N planar mm|Abs delta mm|P vias|N vias", rows)
print(len(parts), "fitted", len(bom), "BOM rows")
