import { Fragment } from "react";
// Physical design in mm. design/layout.py is the editable pad and route schedule.
import data from "./design/board.json";
const layer = (s: string) =>
  (({ T: "top", B: "bottom", "2": "inner1", "3": "inner2" }) as const)[
    s as "T" | "B" | "2" | "3"
  ];
const mapX = (x: number) => x - 55;
const mapY = (y: number) => 14 - y;
const channels = [
  ...new Set(
    data.parts.flatMap((c) => c.pads.map((p) => p.net)).filter(Boolean),
  ),
];
const groups = [
  ["J1", "U1", "J2"],
  [
    "C1",
    "C2",
    "C3",
    "C4",
    "C5",
    "C6",
    "C7",
    "C8",
    "R5",
    "R6",
    "R7",
    "R8",
    "R1",
  ],
  ["U3", "U4", "Y1", "C9", "C12", "C13", "C15", "C16", "R2", "R3", "R4"],
  [
    "U2",
    "L1",
    "C17",
    "C18",
    "C19",
    "C20",
    "R9",
    "R10",
    "C21",
    "C22",
    "C35",
    "C36",
  ],
  [
    "L2",
    "C10",
    "C11",
    "C14",
    ...Array.from({ length: 12 }, (_, i) => "C" + (i + 23)),
  ],
];
const names = ["Interfaces", "Coupling", "Control", "Converter", "Bypass"];
function Device({ c }: { c: (typeof data.parts)[number] }) {
  const i = groups.findIndex((g) => g.includes(c.ref)),
    j = groups[i].indexOf(c.ref);
  const pin = (n: string) => "pin" + n;
  const footprint = (
    <footprint insertionDirection={c.ref === "J2" ? "from_above" : undefined}>
      {c.pads.map((p) => {
        const props = {
          pcbX: (p.x - c.x) * (c.side === "B" ? -1 : 1),
          pcbY: c.y - p.y,
          portHints: [pin(p.pin)],
        };
        return p.drill ? (
          <Fragment key={p.key}>
            <platedhole
              shape="circle"
              holeDiameter={p.drill}
              outerDiameter={p.w}
              {...props}
            />
          </Fragment>
        ) : (
          <Fragment key={p.key}>
            <smtpad
              shape="rect"
              width={p.w}
              height={p.h}
              layer="top"
              {...props}
            />
          </Fragment>
        );
      })}
      {(c.ref === "J1"
        ? data.holes.slice(3)
        : c.ref === "J2"
          ? data.holes.slice(0, 2)
          : []
      ).map(([x, y, d], i) => (
        <Fragment key={i}>
          <hole diameter={d} pcbX={x - c.x} pcbY={c.y - y} />
        </Fragment>
      ))}
    </footprint>
  );
  const passive = c.pads.length === 2;
  const spots = [
    [],
    [],
    [
      [0, 0],
      [6, 0],
      [12, 0],
      [0, -4],
      [1.6, -4],
      [6, -4],
      [11, -4],
      [13, -4],
      [1, 4],
      [3, 4],
      [4.3, -4],
    ],
    [
      [0, 0],
      [4, 0],
      [3, 3],
      [-3, 0],
      [0, -4],
      [1.6, -4],
      [-2, 3],
      [0, 3],
      [3.2, -4],
      [4.8, -4],
      [-4.6, 0],
      [-6.2, 0],
    ],
    [
      [-3, 0],
      [0, 0],
      [-3, -4],
      [-3, -8],
      ...[1, 2, 3, 4, 5, 6].map((n) => [n * 1.6, 0]),
      ...[0, 1, 2, 3, 4].map((n) => [n * 1.6, -4]),
      [11.2, 0],
    ],
  ];
  const attrs = {
    name: c.ref,
    footprint,
    pcbX: mapX(c.x),
    pcbY: mapY(c.y),
    layer: layer(c.side) as "top" | "bottom",
    schX: i === 0 ? (j - 1) * 14 : (spots[i][j]?.[0] ?? (j % 5) * 5),
    schY: i === 0 ? 0 : (spots[i][j]?.[1] ?? -Math.floor(j / 5) * 5),
    schSheetName: names[i],
    schSectionName: names[i] + "Parts",
    connections: Object.fromEntries(
      c.pads.filter((p) => p.net).map((p) => [pin(p.pin), "net." + p.net]),
    ),
  };
  if (passive) {
    const p = { ...attrs, schRotation: 270 };
    if (c.ref.startsWith("R")) return <resistor {...p} resistance={c.value} />;
    if (c.ref.startsWith("L")) return <inductor {...p} inductance={c.value} />;
    return <capacitor {...p} capacitance={c.value} />;
  }
  const labels = Object.fromEntries(
    c.pads.map((p) => [pin(p.pin), p.label + "_" + p.pin]),
  );
  return (
    <chip
      {...attrs}
      manufacturerPartNumber={c.value}
      pinLabels={labels}
      pinAttributes={Object.fromEntries(
        c.pads.flatMap<
          [string, { requiresGround?: boolean; requiresPower?: boolean }]
        >((p) =>
          p.net === "GND"
            ? [[pin(p.pin), { requiresGround: true }]]
            : ["V3V3", "V1V0", "VBUS"].includes(p.net)
              ? [[pin(p.pin), { requiresPower: true }]]
              : [],
        ),
      )}
      noConnect={c.pads.filter((p) => !p.net).map((p) => pin(p.pin))}
    />
  );
}
export default function Adapter() {
  return (
    <board
      width={110}
      height={28}
      thickness={1.6}
      layers={4}
      routeRemaining={false}
      minTraceWidth={0.1}
    >
      {names.map((n, i) => (
        <Fragment key={n}>
          <schematicsheet
            name={n}
            sheetIndex={i}
            sheetWidth={450}
            sheetHeight={330}
          />
        </Fragment>
      ))}
      {names.map((n) => (
        <Fragment key={n}>
          <schematicsection name={n + "Parts"} displayName={n} />
        </Fragment>
      ))}
      {channels.map((n) => (
        <Fragment key={n}>
          <net
            name={n}
            isGroundNet={n === "GND"}
            isPowerNet={["VBUS", "V3V3", "V1V0"].includes(n)}
          />
        </Fragment>
      ))}
      {data.parts.map((c) => (
        <Fragment key={c.ref}>
          <Device c={c} />
        </Fragment>
      ))}
      {data.holes.slice(2, 3).map(([x, y, d], i) => (
        <Fragment key={i}>
          <hole diameter={d} pcbX={mapX(x)} pcbY={mapY(y)} />
        </Fragment>
      ))}
      {data.vias.map((v, i) => (
        <Fragment key={i}>
          <via
            pcbX={mapX(v.x)}
            pcbY={mapY(v.y)}
            outerDiameter={v.d}
            holeDiameter={v.h}
            fromLayer="top"
            toLayer="bottom"
            connectsTo={"net." + v.net}
            tented
          />
        </Fragment>
      ))}
      {data.lines.map((a, i) => (
        <Fragment key={i}>
          <pcbtrace
            layer={layer(a.layer)}
            thickness={a.width}
            route={a.points.map(([x, y]) => ({
              route_type: "wire" as const,
              width: a.width,
              layer: layer(a.layer),
              x: mapX(x),
              y: mapY(y),
            }))}
          />
        </Fragment>
      ))}
      <silkscreentext
        pcbX={12}
        pcbY={0}
        text="NVMe    /    2280    +    PCIe  x2"
        fontSize={1.5}
      />
    </board>
  );
}
