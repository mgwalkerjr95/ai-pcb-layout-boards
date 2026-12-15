// The board, generated from design.json 4.0, 2026-12-10 by round 4's make_tscircuit_kit.py.
// Each part's land pattern (pads in mm, part origin at 0,0, rotation 0, +y up), the nets, the board,
// and the three fixed parts (J1, J2, H1) at their positions. Board origin is the board centre, +y up
// (design.json counts from the lower-left corner: x - 55, y - 14).
// Net names: tscircuit allows no '+', so design.json's +3V3 is V3V3 here and +1V0 is V1V0.

const Fp_J1 = (
  <footprint insertionDirection="from_y_neg">
    <smtpad shape="rect" layer="top" pcbX="-2.75mm" pcbY="3.31mm" width="0.3mm" height="0.7mm" cornerRadius="0.075mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="-2.25mm" pcbY="3.31mm" width="0.3mm" height="0.7mm" cornerRadius="0.075mm" portHints={["pin2"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.75mm" pcbY="3.31mm" width="0.3mm" height="0.7mm" cornerRadius="0.075mm" portHints={["pin3"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.25mm" pcbY="3.31mm" width="0.3mm" height="0.7mm" cornerRadius="0.075mm" portHints={["pin4"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.75mm" pcbY="3.31mm" width="0.3mm" height="0.7mm" cornerRadius="0.075mm" portHints={["pin5"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.25mm" pcbY="3.31mm" width="0.3mm" height="0.7mm" cornerRadius="0.075mm" portHints={["pin6"]} />
    <smtpad shape="rect" layer="top" pcbX="0.25mm" pcbY="3.31mm" width="0.3mm" height="0.7mm" cornerRadius="0.075mm" portHints={["pin7"]} />
    <smtpad shape="rect" layer="top" pcbX="0.75mm" pcbY="3.31mm" width="0.3mm" height="0.7mm" cornerRadius="0.075mm" portHints={["pin8"]} />
    <smtpad shape="rect" layer="top" pcbX="1.25mm" pcbY="3.31mm" width="0.3mm" height="0.7mm" cornerRadius="0.075mm" portHints={["pin9"]} />
    <smtpad shape="rect" layer="top" pcbX="1.75mm" pcbY="3.31mm" width="0.3mm" height="0.7mm" cornerRadius="0.075mm" portHints={["pin10"]} />
    <smtpad shape="rect" layer="top" pcbX="2.25mm" pcbY="3.31mm" width="0.3mm" height="0.7mm" cornerRadius="0.075mm" portHints={["pin11"]} />
    <smtpad shape="rect" layer="top" pcbX="2.75mm" pcbY="3.31mm" width="0.3mm" height="0.7mm" cornerRadius="0.075mm" portHints={["pin12"]} />
    <platedhole shape="circle" pcbX="2.8mm" pcbY="2.2mm" holeDiameter="0.4mm" outerDiameter="0.65mm" portHints={["pin13"]} />
    <platedhole shape="circle" pcbX="2.4mm" pcbY="1.3mm" holeDiameter="0.4mm" outerDiameter="0.65mm" portHints={["pin14"]} />
    <platedhole shape="circle" pcbX="1.6mm" pcbY="1.3mm" holeDiameter="0.4mm" outerDiameter="0.65mm" portHints={["pin15"]} />
    <platedhole shape="circle" pcbX="1.2mm" pcbY="2.2mm" holeDiameter="0.4mm" outerDiameter="0.65mm" portHints={["pin16"]} />
    <platedhole shape="circle" pcbX="0.8mm" pcbY="1.3mm" holeDiameter="0.4mm" outerDiameter="0.65mm" portHints={["pin17"]} />
    <platedhole shape="circle" pcbX="0.4mm" pcbY="2.2mm" holeDiameter="0.4mm" outerDiameter="0.65mm" portHints={["pin18"]} />
    <platedhole shape="circle" pcbX="-0.4mm" pcbY="2.2mm" holeDiameter="0.4mm" outerDiameter="0.65mm" portHints={["pin19"]} />
    <platedhole shape="circle" pcbX="-0.8mm" pcbY="1.3mm" holeDiameter="0.4mm" outerDiameter="0.65mm" portHints={["pin20"]} />
    <platedhole shape="circle" pcbX="-1.2mm" pcbY="2.2mm" holeDiameter="0.4mm" outerDiameter="0.65mm" portHints={["pin21"]} />
    <platedhole shape="circle" pcbX="-1.6mm" pcbY="1.3mm" holeDiameter="0.4mm" outerDiameter="0.65mm" portHints={["pin22"]} />
    <platedhole shape="circle" pcbX="-2.4mm" pcbY="1.3mm" holeDiameter="0.4mm" outerDiameter="0.65mm" portHints={["pin23"]} />
    <platedhole shape="circle" pcbX="-2.8mm" pcbY="2.2mm" holeDiameter="0.4mm" outerDiameter="0.65mm" portHints={["pin24"]} />
    <platedhole shape="pill_hole_with_rect_pad" pcbX="-4.575mm" pcbY="-2mm" rectPadWidth="0.95mm" rectPadHeight="2.28mm" rectBorderRadius="0.475mm" holeWidth="0.55mm" holeHeight="1.6mm" holeOffsetX="0mm" holeOffsetY="0.14mm" portHints={["pin25"]} />
    <platedhole shape="pill" pcbX="-4.39mm" pcbY="1.05mm" outerWidth="1.33mm" outerHeight="1.98mm" holeWidth="0.93mm" holeHeight="1.58mm" portHints={["pin26"]} />
    <platedhole shape="pill" pcbX="-4.295mm" pcbY="3.03mm" outerWidth="0.95mm" outerHeight="1.8mm" holeWidth="0.55mm" holeHeight="1.4mm" portHints={["pin27"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.375mm" pcbY="4.095mm" width="0.7mm" height="0.35mm" cornerRadius="0.0875mm" portHints={["pin28"]} />
    <smtpad shape="rect" layer="top" pcbX="3.375mm" pcbY="4.095mm" width="0.7mm" height="0.35mm" cornerRadius="0.0875mm" portHints={["pin29"]} />
    <platedhole shape="pill" pcbX="4.295mm" pcbY="3.03mm" outerWidth="0.95mm" outerHeight="1.8mm" holeWidth="0.55mm" holeHeight="1.4mm" portHints={["pin30"]} />
    <platedhole shape="pill" pcbX="4.39mm" pcbY="1.05mm" outerWidth="1.33mm" outerHeight="1.98mm" holeWidth="0.93mm" holeHeight="1.58mm" portHints={["pin31"]} />
    <platedhole shape="pill_hole_with_rect_pad" pcbX="4.575mm" pcbY="-2mm" rectPadWidth="0.95mm" rectPadHeight="2.28mm" rectBorderRadius="0.475mm" holeWidth="0.55mm" holeHeight="1.6mm" holeOffsetX="0mm" holeOffsetY="0.14mm" portHints={["pin32"]} />
    <courtyardrect pcbX="0mm" pcbY="-0.99mm" width="10.62mm" height="11.02mm" />
  </footprint>
)

const Fp_J2 = (
  <footprint insertionDirection="from_y_neg">
    <smtpad shape="rect" layer="top" pcbX="-9.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="-9mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin2"]} />
    <smtpad shape="rect" layer="top" pcbX="-8.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin3"]} />
    <smtpad shape="rect" layer="top" pcbX="-8.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin4"]} />
    <smtpad shape="rect" layer="top" pcbX="-8.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin5"]} />
    <smtpad shape="rect" layer="top" pcbX="-8mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin6"]} />
    <smtpad shape="rect" layer="top" pcbX="-7.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin7"]} />
    <smtpad shape="rect" layer="top" pcbX="-7.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin8"]} />
    <smtpad shape="rect" layer="top" pcbX="-7.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin9"]} />
    <smtpad shape="rect" layer="top" pcbX="-7mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin10"]} />
    <smtpad shape="rect" layer="top" pcbX="-6.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin11"]} />
    <smtpad shape="rect" layer="top" pcbX="-6.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin12"]} />
    <smtpad shape="rect" layer="top" pcbX="-6.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin13"]} />
    <smtpad shape="rect" layer="top" pcbX="-6mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin14"]} />
    <smtpad shape="rect" layer="top" pcbX="-5.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin15"]} />
    <smtpad shape="rect" layer="top" pcbX="-5.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin16"]} />
    <smtpad shape="rect" layer="top" pcbX="-5.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin17"]} />
    <smtpad shape="rect" layer="top" pcbX="-5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin18"]} />
    <smtpad shape="rect" layer="top" pcbX="-4.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin19"]} />
    <smtpad shape="rect" layer="top" pcbX="-4.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin20"]} />
    <smtpad shape="rect" layer="top" pcbX="-4.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin21"]} />
    <smtpad shape="rect" layer="top" pcbX="-4mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin22"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin23"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin24"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin25"]} />
    <smtpad shape="rect" layer="top" pcbX="-3mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin26"]} />
    <smtpad shape="rect" layer="top" pcbX="-2.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin27"]} />
    <smtpad shape="rect" layer="top" pcbX="-2.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin28"]} />
    <smtpad shape="rect" layer="top" pcbX="-2.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin29"]} />
    <smtpad shape="rect" layer="top" pcbX="-2mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin30"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin31"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin32"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin33"]} />
    <smtpad shape="rect" layer="top" pcbX="-1mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin34"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin35"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin36"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin37"]} />
    <smtpad shape="rect" layer="top" pcbX="0mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin38"]} />
    <smtpad shape="rect" layer="top" pcbX="0.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin39"]} />
    <smtpad shape="rect" layer="top" pcbX="0.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin40"]} />
    <smtpad shape="rect" layer="top" pcbX="0.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin41"]} />
    <smtpad shape="rect" layer="top" pcbX="1mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin42"]} />
    <smtpad shape="rect" layer="top" pcbX="1.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin43"]} />
    <smtpad shape="rect" layer="top" pcbX="1.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin44"]} />
    <smtpad shape="rect" layer="top" pcbX="1.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin45"]} />
    <smtpad shape="rect" layer="top" pcbX="2mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin46"]} />
    <smtpad shape="rect" layer="top" pcbX="2.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin47"]} />
    <smtpad shape="rect" layer="top" pcbX="2.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin48"]} />
    <smtpad shape="rect" layer="top" pcbX="2.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin49"]} />
    <smtpad shape="rect" layer="top" pcbX="3mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin50"]} />
    <smtpad shape="rect" layer="top" pcbX="3.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin51"]} />
    <smtpad shape="rect" layer="top" pcbX="3.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin52"]} />
    <smtpad shape="rect" layer="top" pcbX="3.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin53"]} />
    <smtpad shape="rect" layer="top" pcbX="4mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin54"]} />
    <smtpad shape="rect" layer="top" pcbX="4.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin55"]} />
    <smtpad shape="rect" layer="top" pcbX="4.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin56"]} />
    <smtpad shape="rect" layer="top" pcbX="4.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin57"]} />
    <smtpad shape="rect" layer="top" pcbX="5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin58"]} />
    <smtpad shape="rect" layer="top" pcbX="7.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin67"]} />
    <smtpad shape="rect" layer="top" pcbX="7.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin68"]} />
    <smtpad shape="rect" layer="top" pcbX="7.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin69"]} />
    <smtpad shape="rect" layer="top" pcbX="8mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin70"]} />
    <smtpad shape="rect" layer="top" pcbX="8.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin71"]} />
    <smtpad shape="rect" layer="top" pcbX="8.5mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin72"]} />
    <smtpad shape="rect" layer="top" pcbX="8.75mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin73"]} />
    <smtpad shape="rect" layer="top" pcbX="9mm" pcbY="-3.775mm" width="0.3mm" height="1.55mm" portHints={["pin74"]} />
    <smtpad shape="rect" layer="top" pcbX="9.25mm" pcbY="3.775mm" width="0.3mm" height="1.55mm" portHints={["pin75"]} />
    <smtpad shape="rect" layer="top" pcbX="-10.35mm" pcbY="3mm" width="1.2mm" height="2.75mm" portHints={["pin76"]} />
    <smtpad shape="rect" layer="top" pcbX="10.35mm" pcbY="3mm" width="1.2mm" height="2.75mm" portHints={["pin77"]} />
    <hole pcbX="-10mm" pcbY="-1.5mm" diameter="1.1mm" />
    <hole pcbX="10mm" pcbY="-1.5mm" diameter="1.6mm" />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="22.4mm" height="9.6mm" />
  </footprint>
)

const Fp_H1 = (
  <footprint>
    <platedhole shape="circle" pcbX="0mm" pcbY="0mm" holeDiameter="2.2mm" outerDiameter="4.4mm" portHints={["pin1"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="4.9mm" height="4.9mm" />
  </footprint>
)

const Fp_U1 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="3mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="2.6mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin2"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="2.2mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin3"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="1.8mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin4"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="1.4mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin5"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="1mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin6"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="0.6mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin7"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="0.2mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin8"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="-0.2mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin9"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="-0.6mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin10"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="-1mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin11"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="-1.4mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin12"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="-1.8mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin13"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="-2.2mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin14"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="-2.6mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin15"]} />
    <smtpad shape="rect" layer="top" pcbX="-3.95mm" pcbY="-3mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin16"]} />
    <smtpad shape="rect" layer="top" pcbX="-3mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin17"]} />
    <smtpad shape="rect" layer="top" pcbX="-2.6mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin18"]} />
    <smtpad shape="rect" layer="top" pcbX="-2.2mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin19"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.8mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin20"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.4mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin21"]} />
    <smtpad shape="rect" layer="top" pcbX="-1mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin22"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.6mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin23"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.2mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin24"]} />
    <smtpad shape="rect" layer="top" pcbX="0.2mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin25"]} />
    <smtpad shape="rect" layer="top" pcbX="0.6mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin26"]} />
    <smtpad shape="rect" layer="top" pcbX="1mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin27"]} />
    <smtpad shape="rect" layer="top" pcbX="1.4mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin28"]} />
    <smtpad shape="rect" layer="top" pcbX="1.8mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin29"]} />
    <smtpad shape="rect" layer="top" pcbX="2.2mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin30"]} />
    <smtpad shape="rect" layer="top" pcbX="2.6mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin31"]} />
    <smtpad shape="rect" layer="top" pcbX="3mm" pcbY="-3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin32"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="-3mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin33"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="-2.6mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin34"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="-2.2mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin35"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="-1.8mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin36"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="-1.4mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin37"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="-1mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin38"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="-0.6mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin39"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="-0.2mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin40"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="0.2mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin41"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="0.6mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin42"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="1mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin43"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="1.4mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin44"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="1.8mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin45"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="2.2mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin46"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="2.6mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin47"]} />
    <smtpad shape="rect" layer="top" pcbX="3.95mm" pcbY="3mm" width="0.8mm" height="0.2mm" cornerRadius="0.05mm" portHints={["pin48"]} />
    <smtpad shape="rect" layer="top" pcbX="3mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin49"]} />
    <smtpad shape="rect" layer="top" pcbX="2.6mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin50"]} />
    <smtpad shape="rect" layer="top" pcbX="2.2mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin51"]} />
    <smtpad shape="rect" layer="top" pcbX="1.8mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin52"]} />
    <smtpad shape="rect" layer="top" pcbX="1.4mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin53"]} />
    <smtpad shape="rect" layer="top" pcbX="1mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin54"]} />
    <smtpad shape="rect" layer="top" pcbX="0.6mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin55"]} />
    <smtpad shape="rect" layer="top" pcbX="0.2mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin56"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.2mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin57"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.6mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin58"]} />
    <smtpad shape="rect" layer="top" pcbX="-1mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin59"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.4mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin60"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.8mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin61"]} />
    <smtpad shape="rect" layer="top" pcbX="-2.2mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin62"]} />
    <smtpad shape="rect" layer="top" pcbX="-2.6mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin63"]} />
    <smtpad shape="rect" layer="top" pcbX="-3mm" pcbY="3.95mm" width="0.2mm" height="0.8mm" cornerRadius="0.05mm" portHints={["pin64"]} />
    <smtpad shape="rect" layer="top" pcbX="0mm" pcbY="0mm" width="4.46mm" height="4.46mm" portHints={["pin65"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="9.2mm" height="9.2mm" />
  </footprint>
)

const Fp_U2 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-1.1375mm" pcbY="0.95mm" width="1.325mm" height="0.6mm" cornerRadius="0.15mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.1375mm" pcbY="0mm" width="1.325mm" height="0.6mm" cornerRadius="0.15mm" portHints={["pin2"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.1375mm" pcbY="-0.95mm" width="1.325mm" height="0.6mm" cornerRadius="0.15mm" portHints={["pin3"]} />
    <smtpad shape="rect" layer="top" pcbX="1.1375mm" pcbY="-0.95mm" width="1.325mm" height="0.6mm" cornerRadius="0.15mm" portHints={["pin4"]} />
    <smtpad shape="rect" layer="top" pcbX="1.1375mm" pcbY="0mm" width="1.325mm" height="0.6mm" cornerRadius="0.15mm" portHints={["pin5"]} />
    <smtpad shape="rect" layer="top" pcbX="1.1375mm" pcbY="0.95mm" width="1.325mm" height="0.6mm" cornerRadius="0.15mm" portHints={["pin6"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="4.1mm" height="3.4mm" />
  </footprint>
)

const Fp_U3 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-1.425mm" pcbY="0.75mm" width="0.9mm" height="0.25mm" cornerRadius="0.0625mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.425mm" pcbY="0.25mm" width="0.9mm" height="0.25mm" cornerRadius="0.0625mm" portHints={["pin2"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.425mm" pcbY="-0.25mm" width="0.9mm" height="0.25mm" cornerRadius="0.0625mm" portHints={["pin3"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.425mm" pcbY="-0.75mm" width="0.9mm" height="0.25mm" cornerRadius="0.0625mm" portHints={["pin4"]} />
    <smtpad shape="rect" layer="top" pcbX="1.425mm" pcbY="-0.75mm" width="0.9mm" height="0.25mm" cornerRadius="0.0625mm" portHints={["pin5"]} />
    <smtpad shape="rect" layer="top" pcbX="1.425mm" pcbY="-0.25mm" width="0.9mm" height="0.25mm" cornerRadius="0.0625mm" portHints={["pin6"]} />
    <smtpad shape="rect" layer="top" pcbX="1.425mm" pcbY="0.25mm" width="0.9mm" height="0.25mm" cornerRadius="0.0625mm" portHints={["pin7"]} />
    <smtpad shape="rect" layer="top" pcbX="1.425mm" pcbY="0.75mm" width="0.9mm" height="0.25mm" cornerRadius="0.0625mm" portHints={["pin8"]} />
    <smtpad shape="rect" layer="top" pcbX="0mm" pcbY="0mm" width="0.2mm" height="1.6mm" portHints={["pin9"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="4.26mm" height="2.5mm" />
  </footprint>
)

const Fp_U4 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-1.1375mm" pcbY="0.95mm" width="1.325mm" height="0.6mm" cornerRadius="0.15mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.1375mm" pcbY="0mm" width="1.325mm" height="0.6mm" cornerRadius="0.15mm" portHints={["pin2"]} />
    <smtpad shape="rect" layer="top" pcbX="-1.1375mm" pcbY="-0.95mm" width="1.325mm" height="0.6mm" cornerRadius="0.15mm" portHints={["pin3"]} />
    <smtpad shape="rect" layer="top" pcbX="1.1375mm" pcbY="-0.95mm" width="1.325mm" height="0.6mm" cornerRadius="0.15mm" portHints={["pin4"]} />
    <smtpad shape="rect" layer="top" pcbX="1.1375mm" pcbY="0mm" width="1.325mm" height="0.6mm" cornerRadius="0.15mm" portHints={["pin5"]} />
    <smtpad shape="rect" layer="top" pcbX="1.1375mm" pcbY="0.95mm" width="1.325mm" height="0.6mm" cornerRadius="0.15mm" portHints={["pin6"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="4.1mm" height="3.4mm" />
  </footprint>
)

const Fp_U5 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.385mm" pcbY="1mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.385mm" pcbY="0.5mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin2"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.385mm" pcbY="0mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin3"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.385mm" pcbY="-0.5mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin4"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.385mm" pcbY="-1mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin5"]} />
    <smtpad shape="rect" layer="top" pcbX="0.385mm" pcbY="-1mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin6"]} />
    <smtpad shape="rect" layer="top" pcbX="0.385mm" pcbY="-0.5mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin7"]} />
    <smtpad shape="rect" layer="top" pcbX="0.385mm" pcbY="0mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin8"]} />
    <smtpad shape="rect" layer="top" pcbX="0.385mm" pcbY="0.5mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin9"]} />
    <smtpad shape="rect" layer="top" pcbX="0.385mm" pcbY="1mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin10"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="3mm" />
  </footprint>
)

const Fp_U6 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.385mm" pcbY="1mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.385mm" pcbY="0.5mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin2"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.385mm" pcbY="0mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin3"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.385mm" pcbY="-0.5mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin4"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.385mm" pcbY="-1mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin5"]} />
    <smtpad shape="rect" layer="top" pcbX="0.385mm" pcbY="-1mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin6"]} />
    <smtpad shape="rect" layer="top" pcbX="0.385mm" pcbY="-0.5mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin7"]} />
    <smtpad shape="rect" layer="top" pcbX="0.385mm" pcbY="0mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin8"]} />
    <smtpad shape="rect" layer="top" pcbX="0.385mm" pcbY="0.5mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin9"]} />
    <smtpad shape="rect" layer="top" pcbX="0.385mm" pcbY="1mm" width="0.55mm" height="0.3mm" cornerRadius="0.075mm" portHints={["pin10"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="3mm" />
  </footprint>
)

const Fp_Y1 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.7mm" pcbY="-0.55mm" width="0.9mm" height="0.8mm" cornerRadius="0.2mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.7mm" pcbY="-0.55mm" width="0.9mm" height="0.8mm" cornerRadius="0.2mm" portHints={["pin2"]} />
    <smtpad shape="rect" layer="top" pcbX="0.7mm" pcbY="0.55mm" width="0.9mm" height="0.8mm" cornerRadius="0.2mm" portHints={["pin3"]} />
    <smtpad shape="rect" layer="top" pcbX="-0.7mm" pcbY="0.55mm" width="0.9mm" height="0.8mm" cornerRadius="0.2mm" portHints={["pin4"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="3mm" height="2.6mm" />
  </footprint>
)

const Fp_L1 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-1.075mm" pcbY="0mm" width="1.25mm" height="2.2mm" cornerRadius="0.25mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="1.075mm" pcbY="0mm" width="1.25mm" height="2.2mm" cornerRadius="0.25mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="3.9mm" height="2.7mm" />
  </footprint>
)

const Fp_L2 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-1.185mm" pcbY="0mm" width="0.98mm" height="3.4mm" cornerRadius="0.245mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="1.185mm" pcbY="0mm" width="0.98mm" height="3.4mm" cornerRadius="0.245mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="4.8mm" height="4.8mm" />
  </footprint>
)

const Fp_D1 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.7875mm" pcbY="0mm" width="0.875mm" height="0.95mm" cornerRadius="0.21875mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.7875mm" pcbY="0mm" width="0.875mm" height="0.95mm" cornerRadius="0.21875mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="2.96mm" height="1.46mm" />
  </footprint>
)

const Fp_R1 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.86mm" height="0.94mm" />
  </footprint>
)

const Fp_R2 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.86mm" height="0.94mm" />
  </footprint>
)

const Fp_R3 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.86mm" height="0.94mm" />
  </footprint>
)

const Fp_R4 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.86mm" height="0.94mm" />
  </footprint>
)

const Fp_R5 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.86mm" height="0.94mm" />
  </footprint>
)

const Fp_R6 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.86mm" height="0.94mm" />
  </footprint>
)

const Fp_R7 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.86mm" height="0.94mm" />
  </footprint>
)

const Fp_R8 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.86mm" height="0.94mm" />
  </footprint>
)

const Fp_R9 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.86mm" height="0.94mm" />
  </footprint>
)

const Fp_R10 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.86mm" height="0.94mm" />
  </footprint>
)

const Fp_R11 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.86mm" height="0.94mm" />
  </footprint>
)

const Fp_R12 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.51mm" pcbY="0mm" width="0.54mm" height="0.64mm" cornerRadius="0.135mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.86mm" height="0.94mm" />
  </footprint>
)

const Fp_C1 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C2 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C3 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C4 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C5 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="2.96mm" height="1.46mm" />
  </footprint>
)

const Fp_C6 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C7 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C8 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="2.96mm" height="1.46mm" />
  </footprint>
)

const Fp_C9 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C10 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C11 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C12 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C13 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C14 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C15 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C16 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C17 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C18 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C19 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C20 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C21 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C22 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C23 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C24 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C25 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="2.96mm" height="1.46mm" />
  </footprint>
)

const Fp_C26 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="2.96mm" height="1.46mm" />
  </footprint>
)

const Fp_C27 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="2.96mm" height="1.46mm" />
  </footprint>
)

const Fp_C28 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C29 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)

const Fp_C30 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="2.96mm" height="1.46mm" />
  </footprint>
)

const Fp_C31 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="2.96mm" height="1.46mm" />
  </footprint>
)

const Fp_C32 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.775mm" pcbY="0mm" width="0.9mm" height="0.95mm" cornerRadius="0.225mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="2.96mm" height="1.46mm" />
  </footprint>
)

const Fp_C33 = (
  <footprint>
    <smtpad shape="rect" layer="top" pcbX="-0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin1"]} />
    <smtpad shape="rect" layer="top" pcbX="0.48mm" pcbY="0mm" width="0.56mm" height="0.62mm" cornerRadius="0.14mm" portHints={["pin2"]} />
    <courtyardrect pcbX="0mm" pcbY="0mm" width="1.82mm" height="0.92mm" />
  </footprint>
)


// ---------------------------------------------------------------------------------------------------------------
// LAYOUT. All coordinates are board coordinates in mm (origin at the board centre, +x right, +y up).
// ---------------------------------------------------------------------------------------------------------------

// Part positions: [x, y, rotation]
const PLACE: Record<string, [number, number, number]> = {
  J1: [-49.75, 0, 270], J2: [-27.75, 0, 90], H1: [52, 0, 0],
  // bridge: USB pins (bottom edge) face the receptacle, PCIe pins (right edge) face the M.2 socket
  U1: [-40.6, 8.1, 0],
  // SuperSpeed: ESD parts at the receptacle, TX capacitors in line
  U5: [-43.6, 0.05, 0], U6: [-43.6, -2.96, 180],
  C19: [-41.95, 1.7, 270], C20: [-41.02, 1.7, 270],
  C22: [-41.6, -3.2, 180], C21: [-41.6, -4.15, 180],
  // USB 2.0 ESD, CC resistors
  U4: [-49.8, 7.05, 0], R7: [-44.75, 2.55, 270], R8: [-53, 12.5, 0],
  // PCIe
  C24: [-34.65, 4.7, 270], C23: [-33.7, 4.7, 270], R1: [-36.3, 2.55, 270], R9: [-34.2, -0.2, 0],
  // JMS583 decoupling
  C6: [-46.15, 10.6, 180], C9: [-46.15, 9.67, 180], C16: [-46.15, 8.74, 180], C7: [-46.15, 5.79, 180],
  C5: [-48.95, 10.2, 180],
  C15: [-43.81, 2.5, 270], C10: [-42.88, 2.5, 270], C11: [-38.2, 2.5, 270], C17: [-37.27, 2.5, 270],
  C12: [-35.52, 7.3, 270], C13: [-35.52, 11.9, 270], C14: [-41.57, 13.3, 180], C18: [-39.34, 13.3, 180],
  // 1.0 V buck
  L1: [-47.25, 12.55, 180], C8: [-50.5, 12.46, 270],
  // crystal
  Y1: [-33.5, 12.55, 0], C1: [-30.55, 12.6, 90], C2: [-31.5, 12.6, 270],
  // flash
  U3: [-26.75, 12.5, 180], C4: [-29.6, 12.2, 90], R3: [-23.75, 12.4, 270],
  // VBUS detect, reset, LED
  R5: [-46.2, 7.75, 0], R6: [-46.2, 6.8, 180], R2: [-53, 7.35, 0], C3: [-53, 6.38, 180],
  D1: [-53, 9.6, 180], R4: [-53, 11, 180],
  // 3.3 V buck
  C25: [-43.74, -5.6, 180], C27: [-41.48, -6.14, 90], C26: [-39.85, -6.14, 90], C28: [-38.62, -6.73, 90],
  U2: [-39.5, -9.4, 180], L2: [-35, -9.2, 0], C29: [-39.9, -11.6, 0],
  R10: [-42.9, -8.12, 0], R11: [-42.9, -9.07, 180], R12: [-42.9, -10.02, 0],
  C30: [-34, -12.4, 180], C31: [-31, -12.4, 0],
  // M.2 socket 3.3 V
  C33: [-24.75, -11.67, 180], C32: [-24.9, -12.87, 180],
}
const at = (ref: string) => {
  const [x, y, r] = PLACE[ref]
  return { pcbX: x + "mm", pcbY: y + "mm", pcbRotation: r }
}

// A hand-drawn track. Points are [x, y], or [x, y, layer] for a via that takes the track to that layer.
// pcbPath wants points in the frame of the part that owns the first pin, so board coordinates are turned back here.
type Pt = [number, number] | [number, number, "top" | "inner1" | "inner2" | "bottom"]
const Route = ({ w, a, b, p = [] }: { w: number; a: string; b: string; p?: Pt[] }) => {
  const [ref, pin] = a.split(".")
  const sel = (s: string) => (s.startsWith("net.") ? s : "." + s.split(".")[0] + " > .pin" + s.split(".")[1])
  const [cx, cy, r] = PLACE[ref]
  const c = Math.cos((-r * Math.PI) / 180), s = Math.sin((-r * Math.PI) / 180)
  let layer: string = "top"
  const path = p.flatMap((q) => {
    const dx = q[0] - cx, dy = q[1] - cy
    const o = { x: +(dx * c - dy * s).toFixed(5), y: +(dx * s + dy * c).toFixed(5) }
    if (!q[2]) return [o]
    const via = { ...o, via: true, fromLayer: layer, toLayer: q[2] }
    layer = q[2]
    // plain points on both sides of the via: without them the copper pours keep no clearance from the track
    // segments that start or end at a via, and short to them
    return [o, via, o]
  })
  // a decoupling track without its own limit would be held to 1 mm; the rail planes do most of that work here
  const cap = /^C/.test(a) || /^C/.test(b)
  return <trace from={sel(a)} to={sel(b)} thickness={w + "mm"} pcbPath={path} {...(cap ? { maxLength: "60mm" } : {})} />
}
// Free vias of one net, drawn as via-only branches of one trace. (A <via /> element would do the same in copper, but
// it is listed as a component of its own, and a via is not a part.)
const Vias = ({ n, anchor, at: list }: { n: string; anchor: string; at: [number, number][] }) => {
  const [ref, pin] = anchor.split(".")
  const [cx, cy, r] = PLACE[ref]
  const c = Math.cos((-r * Math.PI) / 180), s = Math.sin((-r * Math.PI) / 180)
  return (
    <trace from={"." + ref + " > .pin" + pin} to={"net." + n} thickness="0.2mm" maxLength="1000mm"
      pcbPaths={list.map(([x, y], i) => {
        const dx = x - cx, dy = y - cy
        const o = { x: +(dx * c - dy * s).toFixed(5), y: +(dx * s + dy * c).toFixed(5) }
        const via = [o, { ...o, via: true, fromLayer: "top", toLayer: "bottom" }, o] as any[]
        return i === 0 ? ["." + ref + " > .pin" + pin, ...via] : via // the first one starts at the anchor pad
      })} />
  )
}
const Pour = ({ n, layer, o, thermal = false, gap = 0.15 }:
  { n: string; layer: "top" | "inner1" | "inner2" | "bottom"; o?: [number, number][]; thermal?: boolean; gap?: number }) => (
  <copperpour connectsTo={"net." + n} layer={layer} clearance={gap + "mm"} boardEdgeMargin="0.3mm"
    coveredWithSolderMask useThermalReliefs={thermal} outline={o?.map(([x, y]) => ({ x, y }))} />
)

const USB = 0.19, PCIE = 0.23, SIG = 0.15

// [width, from pin, to pin or net, points between]
const ROUTES: [number, string, string, Pt[]?][] = [
  // ---- USB SuperSpeed lane 1 ----
  [USB, "J1.2", "U5.1", [[-45.85, 2.25], [-45.6, 2.5], [-45.6, 2.62], [-45.5, 2.72], [-45.37, 2.72], [-45.27, 2.62], [-45.27, 1.57], [-44.75, 1.05]]],
  [USB, "J1.3", "U5.2", [[-45.95, 1.75], [-44.75, 0.55]]],
  [USB, "U5.1", "U5.10"], [USB, "U5.2", "U5.9"], [USB, "U5.4", "U5.7"], [USB, "U5.5", "U5.6"],
  [USB, "U5.10", "C19.2", [[-42.12, 1.05]]],
  [USB, "U5.9", "C20.2", [[-41.69, 0.55], [-41.02, 1.22]]],
  [USB, "C19.1", "U1.21", [[-41.95, 2.6], [-42, 2.65]]],
  [USB, "C20.1", "U1.22", [[-41.02, 2.2], [-41.6, 2.78]]],
  [USB, "U5.4", "J1.23", [[-44.56, -0.45], [-44.66, -0.35, "bottom"], [-44.72, -0.29], [-44.72, 0.2], [-44.3, 0.62], [-44.3, 0.98], [-44.72, 1.4], [-44.72, 1.755], [-45.11, 2.145], [-48.195, 2.145]]],
  [USB, "U5.5", "J1.22", [[-44.66, -0.95], [-44.7, -0.99, "bottom"], [-45.11, -0.58], [-45.11, -0.05], [-45.01, 0.05], [-45.01, 1.635], [-45.23, 1.855], [-48.195, 1.855]]],
  [USB, "U5.7", "U1.26", [[-42.9, -0.45], [-42.795, -0.555], [-40.2, -0.555], [-39.945, -0.3], [-39.945, 0], [-40.295, 0.35], [-40.295, 0.65], [-39.945, 1], [-39.945, 1.2], [-40.295, 1.55], [-40.295, 1.85], [-39.945, 2.2], [-39.945, 3.5], [-40, 3.555]]],
  [USB, "U5.6", "U1.27", [[-42.9, -0.95], [-42.795, -0.845], [-39.91, -0.845], [-39.655, -0.59], [-39.655, 3.5], [-39.6, 3.555]]],
  // ---- USB SuperSpeed lane 2 ----
  [USB, "J1.10", "U6.6", [[-44.9, -1.75], [-44.7, -1.95]]],
  [USB, "J1.11", "U6.7", [[-44.9, -2.25], [-44.7, -2.45]]],
  [USB, "U6.5", "U6.6"], [USB, "U6.4", "U6.7"], [USB, "U6.2", "U6.9"], [USB, "U6.1", "U6.10"],
  [USB, "U6.5", "U1.28", [[-42.9, -1.95], [-42.795, -2.055], [-42.7, -2.055], [-42.35, -1.705], [-42.2, -1.705], [-41.85, -2.055], [-41.05, -2.055], [-40.7, -1.705], [-40.55, -1.705], [-40.2, -2.055], [-39.4, -2.055], [-39.145, -1.8], [-39.145, 3.5], [-39.2, 3.555]]],
  [USB, "U6.4", "U1.29", [[-42.9, -2.45], [-42.795, -2.345], [-39.11, -2.345], [-38.855, -2.09], [-38.855, 3.5], [-38.8, 3.555]]],
  [USB, "U6.9", "J1.15", [[-44.5, -3.46], [-44.95, -3, "bottom"], [-44.95, -2.245], [-45.34, -1.855], [-48.195, -1.855]]],
  [USB, "U6.10", "J1.14", [[-44.76, -3.96], [-44.95, -3.75, "bottom"], [-45.4, -3.3], [-45.4, -2.365], [-45.62, -2.145], [-48.195, -2.145]]],
  [USB, "U6.2", "C22.2", [[-42.55, -3.46], [-42.29, -3.2]]],
  [USB, "U6.1", "C21.2", [[-42.5, -3.96], [-42.31, -4.15]]],
  [USB, "C22.1", "U1.23", [[-40.4, -3.2, "bottom"], [-40.945, -2.655], [-40.945, -1], [-41.045, -0.9], [-41.235, -0.9], [-41.335, -0.8], [-41.335, -0.6], [-41.235, -0.5], [-41.045, -0.5], [-40.945, -0.4], [-40.945, 0], [-41.045, 0.1], [-41.235, 0.1], [-41.335, 0.2], [-41.335, 0.4], [-41.235, 0.5], [-41.045, 0.5], [-40.945, 0.6], [-40.945, 1], [-41.045, 1.1], [-41.235, 1.1], [-41.335, 1.2], [-41.335, 1.4], [-41.235, 1.5], [-41.045, 1.5], [-40.945, 1.6], [-40.945, 2.985], [-41.14, 3.18, "top"], [-41.2, 3.24]]],
  [USB, "C21.1", "U1.24", [[-40.1, -4.15], [-39.95, -4, "bottom"], [-39.95, -3], [-40.655, -2.295], [-40.655, 3.045], [-40.5, 3.2, "top"], [-40.8, 3.5]]],
  // ---- USB 2.0 ----
  [0.13, "J1.6", "J1.18", [[-46.85, 0.25], [-47, 0.1], [-47, -0.25], [-47.15, -0.4]]],
  [USB, "J1.7", "J1.19", [[-45.89, -0.25], [-45.84, -0.3, "bottom"], [-46.54, 0.4]]],
  [USB, "U4.3", "J1.19", [[-49.8, 6.1, "bottom"], [-49.8, 5.9], [-50.005, 5.695], [-50.005, 0.4], [-49.75, 0.145], [-47.805, 0.145]]],
  [USB, "U4.1", "J1.18", [[-49.8, 8, "bottom"], [-50.295, 7.505], [-50.295, 0.28], [-49.87, -0.145], [-47.805, -0.145]]],
  [USB, "U4.3", "U4.4"], [USB, "U4.1", "U4.6"],
  [USB, "U4.4", "U1.17", [[-47.8, 6.1], [-47.5, 5.8, "bottom"], [-47.3, 5.6], [-44.3, 5.6], [-43.65, 4.95, "top"], [-43.6, 4.9]]],
  [USB, "U4.6", "U1.18", [[-47.6, 8], [-47.5, 7.9, "bottom"], [-47.1, 7.5], [-45.49, 5.89], [-43.94, 5.89], [-43.05, 5, "top"], [-43.2, 4.85]]],
  // ---- PCIe ----
  [PCIE, "U1.41", "J2.41", [[-35.2, 8.3], [-34.915, 8.015], [-34.915, 6.237], [-35.585, 5.567], [-35.585, 1.1], [-35.235, 0.75]]],
  [PCIE, "U1.42", "J2.43", [[-34.9, 8.7], [-34.585, 8.385], [-34.585, 6.1], [-35.255, 5.43], [-35.255, 1.6], [-34.905, 1.25]]],
  [PCIE, "U1.44", "C24.1", [[-34.3, 9.5], [-34.015, 9.215], [-34.015, 5.9], [-34.65, 5.265]]],
  [PCIE, "U1.45", "C23.1", [[-34, 9.9], [-33.685, 9.585], [-33.685, 5.3]]],
  [PCIE, "C24.2", "J2.47", [[-34.65, 3.57], [-34.03, 2.95], [-34.03, 2.65], [-33.63, 2.25]]],
  [PCIE, "C23.2", "J2.49", [[-33.7, 3.65], [-33.6, 3.55], [-33.4, 3.55], [-33.3, 3.45], [-33.3, 3.25], [-33.4, 3.15], [-33.6, 3.15], [-33.7, 3.05], [-33.7, 3], [-33.45, 2.75]]],
  [PCIE, "U1.47", "J2.53", [[-36.18, 10.7], [-35.88, 10.4], [-33.4, 10.4], [-33.115, 10.115], [-33.115, 4.1], [-32.765, 3.75]]],
  [PCIE, "U1.48", "J2.55", [[-36.1, 11.1], [-35.73, 10.73], [-33.1, 10.73], [-32.785, 10.415], [-32.785, 4.6], [-32.435, 4.25]]],
  // ---- crystal ----
  [SIG, "U1.50", "Y1.1", [[-38, 12.6], [-37.7, 12.9], [-35.2, 12.9], [-34.9, 12.6], [-34.9, 12.2], [-34.7, 12]]],
  [0.13, "U1.51", "Y1.3", [[-38.4, 13.1], [-37.83, 13.67], [-33.1, 13.67], [-32.8, 13.37]]],
  [SIG, "Y1.3", "C2.1", [[-31.52, 13.1]]],
  [SIG, "Y1.1", "C1.1", [[-34.2, 11.6], [-33.9, 11.3], [-30.75, 11.3], [-30.55, 11.5]]],
  // ---- REXT, reset, VBUS detect, CC, LED ----
  [SIG, "U1.39", "R1.1", [[-36.2, 7.5], [-36.03, 7.33], [-36.03, 3.33], [-36.3, 3.06]]],
  [0.12, "U1.15", "C3.1", [[-45.05, 5.5], [-45.17, 5.62], [-45.17, 6.06], [-45.39, 6.28], [-47.6, 6.28], [-47.895, 6.575], [-52.325, 6.575]]],
  [SIG, "C3.1", "R2.2"],
  [SIG, "U1.10", "R5.2", [[-45.4, 7.5]]], [SIG, "R5.2", "R6.1"],
  [0.12, "U1.8", "D1.1", [[-45, 8.3], [-45.05, 8.25], [-47.15, 8.25], [-47.8, 8.9], [-51.91, 8.9]]],
  [SIG, "D1.2", "R4.2", [[-53.79, 10.72]]],
  [SIG, "U1.62", "J1.5", [[-43.01, 11.39], [-43.01, 6.44], [-43.35, 6.1, "bottom"], [-42.5, 5.25], [-42.5, -1.45], [-42.95, -1.9], [-44.5, -1.9], [-45.4, -1], [-45.4, 0.31], [-45.84, 0.75, "top"]]],
  [SIG, "R7.1", "net.CC1", [[-44.75, 3.68, "bottom"], [-44.72, 3.65], [-42.5, 3.65]]],
  [SIG, "U1.61", "J1.17", [[-42.4, 12.7], [-42.7, 13], [-42.7, 13.15, "bottom"], [-43.2, 13.65], [-53.9, 13.65], [-54.2, 13.35], [-54.2, -0.5], [-53.9, -0.8]]],
  [SIG, "R8.1", "net.CC2", [[-54.2, 12.5, "bottom"], [-54.2, 12.7]]],
  // ---- M.2 sideband ----
  [SIG, "U1.54", "J2.50", [[-39.6, 11.44], [-39.77, 11.27, "bottom"], [-39.77, 10.97], [-39.6, 10.8], [-37, 10.8], [-36.2, 10], [-36.2, 4.4], [-35.9, 4.1], [-23.35, 4.1], [-22.75, 3.5], [-22.75, 3, "top"]]],
  [0.12, "U1.55", "J2.52", [[-40, 11.68], [-40.18, 11.5], [-40.18, 10.7, "bottom"], [-39.93, 10.45], [-37.1, 10.45], [-36.5, 9.85], [-36.5, 4.1], [-36.2, 3.8], [-25.45, 3.8], [-25.15, 3.5, "top"]]],
  [SIG, "R9.2", "net.CLKREQ_N", [[-33.69, -0.9, "bottom"], [-35.7, 1.11], [-35.7, 3.8]]],
  // ---- SPI flash ----
  [SIG, "U1.3", "U3.2", [[-43.95, 10.3], [-43.9, 10.25, "bottom"], [-44.05, 10.4], [-44.05, 11.41], [-42.86, 12.6], [-38.2, 12.6], [-37.15, 13.65], [-26.4, 13.65], [-26.2, 13.45], [-26.2, 12.25, "top"]]],
  [0.1, "U1.4", "U3.6", [[-44.2, 9.85], [-43.435, 9.85, "bottom"], [-43.2, 9.85], [-43, 10.05], [-43, 12], [-42.7, 12.3], [-38.08, 12.3], [-37.03, 13.35], [-28.7, 13.35], [-27.95, 12.6], [-27.3, 12.6, "top"], [-27.45, 12.75]]],
  [0.13, "U1.5", "U3.5", [[-43.95, 9.5], [-43.9, 9.45, "bottom"], [-43.885, 9.435], [-42.9, 9.435], [-42.7, 9.635], [-42.7, 11.75], [-42.45, 12], [-37.95, 12], [-36.9, 13.05], [-30.6, 13.05], [-29.7, 12.15], [-27.15, 12.15], [-26.8, 12.5], [-26.8, 13], [-27, 13.2], [-27.3, 13.2, "top"]]],
  [SIG, "U1.7", "U3.1", [[-43.965, 8.7], [-43.845, 8.58, "bottom"], [-43.835, 8.57], [-42.6, 8.57], [-42.4, 8.77], [-42.4, 11.5], [-42.2, 11.7], [-37.83, 11.7], [-36.78, 12.75], [-30.72, 12.75], [-29.82, 11.85], [-26.4, 11.85], [-26.2, 11.65, "top"], [-26.1, 11.75]]],
  [SIG, "U3.1", "R3.2", [[-23.89, 11.75]]],
  // ---- 3.3 V to the small loads ----
  [0.2, "U1.6", "C16.1", [[-45.3, 9.1], [-45.5, 8.9]]],
  [SIG, "U1.6", "net.V3V3", [[-44.2, 9.02], [-43.435, 9.02, "bottom"], [-44.2, 9.02], [-44.62, 8.6]]],
  [0.2, "U1.11", "net.V3V3", [[-43.7, 7.1, "bottom"], [-43.4, 6.8], [-37.2, 6.8], [-37, 6.6], [-37, 4], [-36.95, 3.95]]],
  [0.12, "U1.56", "net.V3V3", [[-40.4, 11.6], [-40.75, 11.25, "bottom"], [-40.75, 10.3], [-40.55, 10.1], [-37.3, 10.1], [-37, 9.8], [-37, 6.6]]],
  [0.2, "U1.32", "C17.1", [[-37.6, 3.5], [-37.3, 3.2]]],
  [0.2, "C17.1", "net.V3V3", [[-37.27, 3.6], [-36.95, 3.95, "bottom"]]],
  [0.2, "U1.52", "C18.1", [[-38.8, 12.8]]],
  [0.2, "U1.52", "net.V3V3", [[-38.8, 11.56], [-38.5, 11.26, "bottom"], [-38.45, 11.2], [-29.05, 11.2], [-29, 11.15, "top"]]],
  [0.2, "C4.1", "net.V3V3", [[-29.6, 11.4], [-29, 11.15]]], [0.2, "C4.1", "U3.8"], [0.2, "U3.8", "U3.7"],
  [0.2, "U3.3", "R3.1", [[-24.2, 12.75]]], [0.2, "U3.3", "net.V3V3", [[-24.47, 12.75, "bottom"]]],
  [0.2, "R2.1", "net.V3V3", [[-53.51, 8.1, "bottom"], [-53.01, 8.6], [-44.6, 8.6], [-44.3, 8.3], [-44.3, 7.7], [-43.7, 7.1], [-43.4, 6.8]]],
  [0.2, "R4.1", "net.V3V3", [[-51.75, 11, "bottom"], [-51.75, 8.6]]],
  [0.2, "R9.1", "net.V3V3", [[-35.45, -0.2, "bottom"]]],
  // ---- 1.0 V ----
  [0.2, "U1.2", "net.V1V0", [[-43.85, 10.7], [-43.6, 10.95, "bottom"]]],
  [SIG, "U1.2", "C9.1", [[-45.05, 10.7], [-45.17, 10.58], [-45.17, 9.95], [-45.45, 9.67]]],
  [0.2, "U1.20", "net.V1V0", [[-42.4, 5.2]]], [0.2, "U1.25", "net.V1V0", [[-40.4, 5.25, "bottom"]]],
  [0.2, "U1.30", "net.V1V0", [[-38.4, 5.2]]], [0.2, "U1.31", "net.V1V0", [[-38, 5.2]]],
  [0.2, "U1.33", "net.V1V0", [[-37.7, 5.1]]], [0.2, "U1.36", "net.V1V0", [[-37.7, 6.2, "bottom"]]],
  [0.2, "U1.40", "net.V1V0", [[-37.7, 7.9]]], [0.2, "U1.43", "net.V1V0", [[-37.7, 9.2, "bottom"]]],
  [0.2, "U1.46", "net.V1V0", [[-37.7, 10.3]]], [0.2, "U1.49", "net.V1V0", [[-37.6, 11]]],
  [0.2, "U1.20", "C10.1", [[-42.4, 3.4], [-42.6, 3.2]]], [0.2, "U1.30", "C11.1", [[-38.4, 3.3]]],
  [0.2, "U1.40", "C12.1"], [0.2, "U1.49", "C13.1", [[-37.6, 12.6], [-35.76, 12.6]]],
  [0.2, "U1.53", "C14.1", [[-39.2, 12.5], [-39.42, 12.72], [-40.8, 12.72], [-41, 12.92]]],
  [0.2, "U1.53", "net.V1V0", [[-39.17, 11.27, "bottom"]]],
  [SIG, "U1.19", "C15.1", [[-42.8, 3.7], [-42.95, 3.55], [-43.5, 3.55], [-43.81, 3.24]]],
  [0.3, "U1.64", "L1.1", [[-43.6, 12.45], [-43.75, 12.6]]],
  // ---- VBUS ----
  [0.4, "J1.4", "J1.21"], [0.4, "J1.9", "J1.16"],
  [0.2, "U1.1", "C6.1", [[-45.4, 11.1], [-45.67, 10.83]]],
  [0.2, "C6.1", "C5.1", [[-45.67, 10.7], [-46.09, 11.12], [-46.95, 11.12], [-47.27, 10.8], [-47.27, 10.2]]],
  [0.2, "U1.16", "C7.1", [[-45.4, 5.1], [-45.67, 5.37]]], [0.3, "U1.16", "net.VBUS", [[-45.25, 5.0], [-45.4, 4.8, "bottom"]]],
  [0.3, "U4.5", "net.VBUS", [[-47.62, 7.3, "bottom"]]], [0.2, "R5.1", "net.VBUS", [[-46.71, 7.6], [-47.01, 7.3], [-47.62, 7.3]]],
  [0.2, "R12.1", "net.VBUS", [[-44.1, -10.02, "bottom"]]],
  // ---- 3.3 V buck: bootstrap, feedback, enable ----
  [0.2, "U2.6", "C29.1", [[-40.64, -11.34]]],
  [SIG, "U2.4", "R10.2", [[-41.8, -8.45], [-42.15, -8.1]]], [SIG, "R10.2", "R11.1"],
  [SIG, "U2.5", "R12.2", [[-41.8, -9.4], [-42.35, -9.95]]],
  [SIG, "R10.1", "C30.1", [[-44.1, -8.12, "bottom"], [-44.7, -8.72], [-44.7, -11.5], [-43, -13.2], [-34.5, -13.2], [-34.3, -13.4, "top"], [-33.6, -13.4], [-33.225, -13.0]]],
]

// Ground pins with their own via beside the pad (the top pour joins them too).
const GND_PINS: [number, string, Pt[]][] = [
  [0.2, "J1.12", [[-45.85, -2.8]]],
  [0.2, "C10.2", [[-43.05, 1.56]]],
  [0.25, "U5.8", [[-42, 0.05]]], [0.25, "U6.3", [[-42.75, -2.92]]],
  [0.25, "C11.2", [[-38.2, 1.42]]], [0.25, "C17.2", [[-37.27, 1.42]]], [0.2, "R1.2", [[-36.3, 1.42]]],
  [0.25, "C12.2", [[-35.6, 6.27]]], [0.25, "C13.2", [[-36.1, 11.75]]],
  [0.25, "C18.2", [[-40.45, 13.25]]], [0.2, "U1.63", [[-43.2, 12.8], [-43.35, 13.1]]],
  [0.2, "Y1.2", [[-32.08, 12]]], [0.2, "C4.2", [[-29, 12.62]]], [0.2, "U3.4", [[-24.6, 13.43]]],
  [0.4, "C8.2", [[-51.3, 11.75]]], [0.4, "C5.2", [[-50.45, 10.2]]],
  [0.3, "C9.2", [[-47.2, 9.45]]], [0.3, "C7.2", [[-46.6, 5.15]]], [0.2, "R6.2", [[-47.25, 6.72]]],
  [0.3, "U4.2", [[-51.8, 7.05]]], [0.2, "C3.2", [[-53.48, 5.7]]], [0.2, "R8.2", [[-51.9, 12.5]]],
  [0.2, "R11.2", [[-44.1, -9.07]]], [0.5, "C25.2", [[-45.3, -5.3]]],
  [0.5, "C30.2", [[-35.5, -12.1]]], [0.5, "C31.2", [[-29.5, -12.1]]],
  [0.5, "C32.2", [[-26.4, -12.87]]], [0.3, "C33.2", [[-25.8, -11.67]]],
  ...([[1, -9.25], [3, -8.65], [9, -7.25], [15, -5.75], [21, -4.25], [27, -2.75], [33, -1.25], [39, 0.25], [45, 1.75],
    [51, 3.25], [57, 4.75], [71, 8.25], [73, 8.85], [75, 9.45]] as [number, number][])
    .map(([pin, y]): [number, string, Pt[]] => [0.25, "J2." + pin, [[-30.4, y]]]),
]
// Ground links between neighbouring pads
const GND_LINKS: [number, string, string, Pt[]?][] = [
  // low-resistance ground and heat path out of the buck converter
  [0.6, "U2.1", "net.GND", [[-38.4, -11.2]]], [0.6, "U2.1", "net.GND", [[-37.9, -11.2]]], [0.6, "U2.1", "net.GND", [[-37.5, -10.5]]],
  [0.3, "J1.1", "J1.24"], [0.2, "U1.60", "U1.65", [[-42, 10]]], [0.2, "C14.2", "U1.60"], [0.2, "R7.2", "C15.2"], [0.2, "C15.2", "C10.2"], [0.2, "Y1.4", "Y1.2"], [0.15, "C2.2", "C1.2"],
  [0.2, "Y1.2", "C2.2"], [0.3, "C6.2", "C9.2"], [0.3, "C9.2", "C16.2"], [0.2, "C33.2", "C32.2"],
]

// Free vias: thermal vias, rail vias and ground stitching
const VIAS: Record<string, [number, number][]> = {
  GND: [
    // exposed pad of U1
    ...[-41.95, -41.05, -40.15, -39.25].flatMap((x) => [6.35, 7.25, 8.15, 9.05].map((y): [number, number] => [x, y])),
    // socket anchor tab
    [-31.7, -11.29], [-31, -11.29], [-30.3, -11.29], [-29.6, -11.29],
    // beside the SuperSpeed layer changes
    [-43.4, -1.45],     [-39.2, -3.2],
    // bridge supply capacitors
    [-47.85, 9.32], [-48.6, 9.33], [-50.45, 9.55],
    // buck: input capacitor returns, U2 ground, output capacitors
    [-40.665, -5.4], [-40.665, -4.78], [-39, -5.3], [-39, -4.7], [-38.4, -5.5], [-37.8, -5.9], [-45.3, -5.95],
    [-38.7, -11.2], [-38.1, -11.2], [-37.5, -11.2], [-37.4, -10.55], [-38.7, -11.85], [-38.1, -11.85], [-37.5, -11.85], [-36.8, -11.85],
    [-35.5, -12.75], [-29.5, -12.75],
    // ground stitching
    [-54.2, -13.3], [-54.2, -10.64], [-54.2, -7.98], [-54.2, -5.32], [-53.8, -3.6], [-53.7, 3.6], [-53.4, 0], [-52, -5.6], [-52, 0],
    [-51.65, 5.4], [-51.47, -13.3], [-51.47, -10.64], [-51.47, -7.98], [-51, -5.6], [-51, -3.6], [-51, 3.6], [-49.13, -3.06], [-49.13, 3.06],
    [-48.73, -13.3], [-48.73, -10.64], [-48.73, -7.98], [-48, -5.6], [-46.8, -5.5], [-46, -13.3], [-46, -10.64], [-46, -7.98], [-45.45, -4.2],
    [-44.95, -4.75], [-44.35, -4.5], [-43.67, -13.3], [-41.5, -1.45], [-40.53, -12.5], [-39.1, -4.05], [-37.8, -12.5], [-37.8, -2.66], [-37.8, 0],
    [-35.6, -5], [-35.5, -3], [-34.46, 2.17], [-33.66, -4], [-27.9, 10.3], [-27.78, -4], [-27.78, -1.12], [-27.78, 1.77], [-27.78, 4.65],
    [-27.78, 7.53], [-25.24, -1.12], [-25.24, 1.77], [-24.84, 10.42], [-21.9, -4], [-21.9, -1.12], [-21.9, 4.65], [-21.9, 10.42], [-20.6, -13.3],
    [-20.6, -7.98], [-20.6, -2.66], [-20.6, 7.98], [-20.6, 13.3], [-15.61, -13.3], [-15.61, -7.98], [-15.61, -2.66], [-15.61, 2.66], [-15.61, 7.98],
    [-15.61, 13.3], [-10.63, -13.3], [-10.63, -7.98], [-10.63, -2.66], [-10.63, 2.66], [-10.63, 7.98], [-10.63, 13.3], [-5.64, -13.3], [-5.64, -7.98],
    [-5.64, -2.66], [-5.64, 2.66], [-5.64, 7.98], [-5.64, 13.3], [-0.65, -13.3], [-0.65, -7.98], [-0.65, -2.66], [-0.65, 2.66], [-0.65, 7.98],
    [-0.65, 13.3], [4.33, -13.3], [4.33, -7.98], [4.33, -2.66], [4.33, 2.66], [4.33, 7.98], [4.33, 13.3], [9.32, -13.3], [9.32, -7.98],
    [9.32, -2.66], [9.32, 2.66], [9.32, 7.98], [9.32, 13.3], [14.31, -13.3], [14.31, -7.98], [14.31, -2.66], [14.31, 2.66], [14.31, 7.98],
    [14.31, 13.3], [19.29, -13.3], [19.29, -7.98], [19.29, -2.66], [19.29, 2.66], [19.29, 7.98], [19.29, 13.3], [24.28, -13.3], [24.28, -7.98],
    [24.28, -2.66], [24.28, 2.66], [24.28, 7.98], [24.28, 13.3], [29.27, -13.3], [29.27, -7.98], [29.27, -2.66], [29.27, 2.66], [29.27, 7.98],
    [29.27, 13.3], [34.25, -13.3], [34.25, -7.98], [34.25, -2.66], [34.25, 2.66], [34.25, 7.98], [34.25, 13.3], [39.24, -13.3], [39.24, -7.98],
    [39.24, -2.66], [39.24, 2.66], [39.24, 7.98], [39.24, 13.3], [44.23, -13.3], [44.23, -7.98], [44.23, -2.66], [44.23, 2.66], [44.23, 7.98],
    [44.23, 13.3], [49.21, -13.3], [49.21, -7.98], [49.21, -2.66], [49.21, 2.66], [49.21, 7.98], [49.21, 13.3], [54.2, -13.3], [54.2, -7.98],
    [54.2, -2.66], [54.2, 2.66], [54.2, 7.98], [54.2, 13.3],
  ],
  V1V0: [[-49.45, 13.1], [-49.45, 12.45], [-49.45, 11.8], [-48.75, 11.15], [-48.1, 11.15],
    [-41.6, 5.25], [-39.2, 5.25], [-38, 5.25], [-37.7, 7.5], [-37.7, 8.4]],
  VBUS: [[-42.32, -5.2], [-42.32, -5.85], [-43.9, -6.85], [-43.25, -6.85], [-42.6, -6.85], [-47.27, 10.8], [-47.27, 10.2], [-40.665, -7.25], [-40.665, -6.6], [-39.2, -7.75]],
  V3V3: [
    [-34.3, -11.28], [-33.7, -11.28], [-33.1, -11.28], [-32.5, -11.3], [-32.5, -12.1], [-32.5, -12.75],
    [-32.95, -10.3], [-32.95, -9.65], [-32.95, -9], [-32.95, -8.35], [-32.95, -7.7],
    ...[-9, -8.2, -7.4, -6.6, -5.8, -5].flatMap((y) => [-25.2, -25.9].map((x): [number, number] => [x, y])).filter(([x, y]) => !(x < -25.5 && y < -8.9)),
    [-27.2, -11.7], [-26.6, -11.7], [-23.4, -10.1], [-24, -10.1], [-24.6, -10.1],
    [-25.2, 8], [-25.2, 8.7], [-25.9, 7.7], [-25.9, 8.4],
  ],
}

// the pad each net's free vias are tied to in the netlist
const ANCHOR: Record<string, string> = { GND: "U1.65", V1V0: "C8.1", VBUS: "C25.1", V3V3: "C30.1" }

type Outline = [number, number][]
// Copper areas. Where outlines overlap, the later one wins and the earlier one keeps its clearance from it.
const POURS: [string, "top" | "inner1" | "inner2" | "bottom", Outline | undefined, boolean, number][] = [
  // inner1 is one unbroken ground plane: the return of every top-layer pair
  ["GND", "inner1", undefined, false, 0.15],
  // inner2 is ground under the bottom-layer pairs, and carries the rails elsewhere
  ["GND", "inner2", undefined, false, 0.15],
  ["VBUS", "inner2", [[-48, 1.5], [-45.5, 1.5], [-45.5, -1.25], [-44.1, -1.25], [-44.1, 4.05], [-45.9, 4.05], [-45.9, 6.6], [-48.2, 6.6],
    [-48.2, 9.9], [-47.75, 9.9], [-47.75, 11.2], [-44.75, 11.2], [-44.75, 5.3], [-44.15, 4.6], [-43.5, 4.4], [-43.5, -1.25], [-42.95, -1.25], [-42.95, -4.75],
    [-39.7, -4.75], [-39.7, -6.2], [-37.6, -6.4], [-37.6, -8], [-39.2, -8.4], [-43.6, -10.4], [-44.6, -10.4], [-44.6, -2.4], [-45.6, -2.4], [-46.5, -1.55], [-48, -1.55]], false, 0.15],
  ["V1V0", "inner2", [[-50, 13.65], [-37.15, 13.65], [-37.15, 4.85], [-44.6, 4.85], [-44.6, 11.35], [-47.6, 11.35], [-47.6, 10.85], [-50, 10.85]], false, 0.15],
  ["V3V3", "inner2", [[-37, 13.65], [-21.5, 13.65], [-21.5, -13.65], [-37, -13.65], [-37, 3.2], [-37.4, 3.2], [-37.4, 4.6], [-37, 4.6]], false, 0.15],
  // top: ground, and the power copper
  ["GND", "top", undefined, true, 0.15],
  ["V1V0", "top", [[-42.65, 4.7], [-37.2, 4.7], [-37.2, 11.5], [-38.15, 11.5], [-38.15, 5.72], [-42.65, 5.72]], false, 0.12],
  ["V1V0", "top", [[-51, 13.7], [-47.65, 13.7], [-47.65, 10.85], [-49.75, 10.85], [-49.75, 12.65], [-51, 12.65]], false, 0.15],
  ["LXO", "top", [[-46.8, 13.3], [-45.5, 13.3], [-45.2, 12.75], [-44.2, 12.75], [-44.2, 12.45], [-45.2, 12.3], [-45.5, 11.8], [-46.8, 11.8]], false, 0.15],
  ["VBUS", "top", [[-44.2, -7.15], [-44.2, -6.55], [-43.4, -6.4], [-43.4, -4.95], [-41.8, -4.95], [-41.8, -6.35], [-38.2, -6.75], [-37.75, -7.2],
    [-37.65, -8.8], [-39.1, -8.8], [-39.1, -8], [-39.5, -7.6], [-41.9, -7.6], [-42, -7.15]], false, 0.15],
  ["SW", "top", [[-39.75, -9.1], [-37.65, -9.1], [-37.2, -8.6], [-36.7, -7.5], [-35.7, -7.5], [-35.7, -10.9], [-36.7, -10.9], [-37, -10.1],
    [-37.6, -9.7], [-39.2, -9.7], [-39.2, -11.91], [-39.75, -11.91]], false, 0.15],
  ["V3V3", "top", [[-34.35, -7.5], [-32.65, -7.5], [-32.2, -11.1], [-32.2, -11.72], [-28.9, -11.72], [-28.3, -11.1], [-25.2, -11.1], [-24.9, -10.6], [-24.9, -9.3], [-29.8, -9.3], [-29.8, -4.75], [-23.2, -4.75], [-23.2, -13.7], [-34, -13.7], [-34, -11.8], [-34.7, -11.55], [-34.7, -11]], false, 0.15],
  ["V3V3", "top", [[-26.9, 7.45], [-26.9, 8.95], [-25.5, 9.15], [-23.2, 9.15], [-23.2, 7.85], [-24.75, 7.75], [-24.9, 7.45]], false, 0.15],
  // bottom: ground, and a second 3.3 V path from the buck to the socket
  ["GND", "bottom", undefined, true, 0.15],
  ["V3V3", "bottom", [[-34.8, -13.65], [-34.8, -7.3], [-31, -4.6], [-22.8, -4.6], [-22.8, -13.65]], false, 0.15],
]

const Layout = () => (
  <>
    {ROUTES.map(([w, a, b, p], i) => <Route key={"r" + i} w={w} a={a} b={b} p={p} />)}
    {GND_LINKS.map(([w, a, b, p], i) => <Route key={"l" + i} w={w} a={a} b={b} p={p} />)}
    {GND_PINS.map(([w, a, p], i) => (
      <Route key={"g" + i} w={w} a={a} b="net.GND"
        p={p.map((q, k): Pt => (k === p.length - 1 ? [q[0], q[1], "bottom"] : q))} />
    ))}
    {Object.entries(VIAS).map(([n, l]) => <Vias key={n} n={n} anchor={ANCHOR[n]} at={l} />)}
    {POURS.map(([n, layer, o, thermal, gap], i) => <Pour key={"p" + i} n={n} layer={layer} o={o} thermal={thermal} gap={gap} />)}
  </>
)

export default () => (
  <board
    width="110mm"
    height="28mm"
    layers={4}
    thickness="1.6mm"
    material="fr4"
    minTraceWidth="0.1mm"
    nominalTraceWidth="0.15mm"
    minPadEdgeToPadEdgeClearance="0.1mm"
    minTraceToPadEdgeClearance="0.1mm"
    minViaEdgeToPadEdgeClearance="0.1mm"
    minTraceToHoleEdgeClearance="0.2mm"
    minViaHoleDiameter="0.2mm"
    minViaPadDiameter="0.5mm"
    minViaHoleEdgeToViaHoleEdgeClearance="0.2mm"
    minPlatedHoleDrillEdgeToDrillEdgeClearance="0.45mm"
    minBoardEdgeClearance="0.2mm"
    pcbStyle={{ viaPadDiameter: "0.5mm", viaHoleDiameter: "0.2mm" }}
    defaultViaTenting
    isViaInPadAllowed
    routeRemaining={false}
  >
    <connector name="J1" manufacturerPartNumber="C-ARA1-AK512" footprint={Fp_J1} pinLabels={{ pin1: "A1_GND", pin2: "A2_TX1P", pin3: "A3_TX1N", pin4: "A4_VBUS", pin5: "A5_CC1", pin6: "A6_DP", pin7: "A7_DN", pin8: "A8_SBU1", pin9: "A9_VBUS", pin10: "A10_RX2N", pin11: "A11_RX2P", pin12: "A12_GND", pin13: "B1_GND", pin14: "B2_TX2P", pin15: "B3_TX2N", pin16: "B4_VBUS", pin17: "B5_CC2", pin18: "B6_DP", pin19: "B7_DN", pin20: "B8_SBU2", pin21: "B9_VBUS", pin22: "B10_RX1N", pin23: "B11_RX1P", pin24: "B12_GND", pin25: "SH_SHIELD_25", pin26: "SH_SHIELD_26", pin27: "SH_SHIELD_27", pin28: "SH_SHIELD_28", pin29: "SH_SHIELD_29", pin30: "SH_SHIELD_30", pin31: "SH_SHIELD_31", pin32: "SH_SHIELD_32" }} noConnect={["pin8", "pin20"]} {...at("J1")} allowOffBoard />
    <connector name="J2" footprint={Fp_J2} pinLabels={{ pin1: "GND_1", pin2: "P3_3V_2", pin3: "GND_3", pin4: "P3_3V_4", pin5: "PETn3", pin6: "N_C_6", pin7: "PETp3", pin8: "N_C_8", pin9: "GND_9", pin10: "DAS_DSS", pin11: "PERn3", pin12: "P3_3V_12", pin13: "PERp3", pin14: "P3_3V_14", pin15: "GND_15", pin16: "P3_3V_16", pin17: "PETn2", pin18: "P3_3V_18", pin19: "PETp2", pin20: "N_C_20", pin21: "GND_21", pin22: "N_C_22", pin23: "PERn2", pin24: "N_C_24", pin25: "PERp2", pin26: "N_C_26", pin27: "GND_27", pin28: "N_C_28", pin29: "PETn1", pin30: "N_C_30", pin31: "PETp1", pin32: "N_C_32", pin33: "GND_33", pin34: "N_C_34", pin35: "PERn1", pin36: "N_C_36", pin37: "PERp1", pin38: "DEVSLP", pin39: "GND_39", pin40: "SMB_CLK", pin41: "PERn0", pin42: "SMB_DATA", pin43: "PERp0", pin44: "ALERT", pin45: "GND_45", pin46: "N_C_46", pin47: "PETn0", pin48: "N_C_48", pin49: "PETp0", pin50: "PERST", pin51: "GND_51", pin52: "CLKREQ", pin53: "REFCLKn", pin54: "PEWAKE", pin55: "REFCLKp", pin56: "MFG_DATA", pin57: "GND_57", pin58: "MFG_CLK", pin67: "N_C_67", pin68: "SUSCLK", pin69: "PEDET", pin70: "P3_3V_70", pin71: "GND_71", pin72: "P3_3V_72", pin73: "GND_73", pin74: "P3_3V_74", pin75: "GND_75", pin76: "TAB_76", pin77: "TAB_77" }} noConnect={["pin5", "pin6", "pin7", "pin8", "pin10", "pin11", "pin13", "pin17", "pin19", "pin20", "pin22", "pin23", "pin24", "pin25", "pin26", "pin28", "pin29", "pin30", "pin31", "pin32", "pin34", "pin35", "pin36", "pin37", "pin38", "pin40", "pin42", "pin44", "pin46", "pin48", "pin54", "pin56", "pin58", "pin67", "pin68", "pin69"]} {...at("J2")} />
    <chip name="H1" footprint={Fp_H1} {...at("H1")} />
    <chip name="U1" manufacturerPartNumber="JMS583" footprint={Fp_U1} pinLabels={{ pin1: "VDDREG", pin2: "VCCK_2", pin3: "GPIO0_SPI_SO", pin4: "GPIO1_SPI_SCK", pin5: "GPIO2_SPI_SI", pin6: "VCCO_6", pin7: "GPIO3_SPI_CE", pin8: "GPIO4_LED", pin9: "GPIO5", pin10: "GPIO6_VBUS_DET", pin11: "VCCO_11", pin12: "GPIO7", pin13: "UAO_GPIO8", pin14: "UAI_GPIO9", pin15: "RST", pin16: "VBUS", pin17: "DM", pin18: "DP", pin19: "AVDD33", pin20: "U_AVDDL_20", pin21: "U_TXP1", pin22: "U_TXN1", pin23: "U_TXN2", pin24: "U_TXP2", pin25: "U_AVDDL_25", pin26: "U_RXP1", pin27: "U_RXN1", pin28: "U_RXN2", pin29: "U_RXP2", pin30: "U_AVDDL_30", pin31: "VCCK_31", pin32: "VCCO_32", pin33: "P_AVDDL_33", pin34: "P_RXN1", pin35: "P_RXP1", pin36: "P_AVDDL_36", pin37: "P_TXN1", pin38: "P_TXP1", pin39: "REXT", pin40: "P_AVDDL_40", pin41: "P_RXN0", pin42: "P_RXP0", pin43: "P_AVDDL_43", pin44: "P_TXN0", pin45: "P_TXP0", pin46: "C_AVDDL", pin47: "P_CLKN", pin48: "P_CLKP", pin49: "P_AVDDL_49", pin50: "XIN", pin51: "XOUT", pin52: "XAVDDH", pin53: "VCCK_53", pin54: "P_RSTN", pin55: "P_CLKREQN", pin56: "VCCO_56", pin57: "GPIO12", pin58: "MODE0_GPIO11", pin59: "MODE1_GPIO10", pin60: "TME", pin61: "CC2", pin62: "CC1", pin63: "GND", pin64: "LXO", pin65: "EPAD" }} noConnect={["pin9", "pin12", "pin13", "pin14", "pin34", "pin35", "pin37", "pin38", "pin57", "pin58", "pin59"]} {...at("U1")} />
    <chip name="U2" manufacturerPartNumber="TPS563201DDCR" footprint={Fp_U2} pinLabels={{ pin1: "GND", pin2: "SW", pin3: "VIN", pin4: "VFB", pin5: "EN", pin6: "VBST" }} {...at("U2")} />
    <chip name="U3" manufacturerPartNumber="W25Q16JVUXIQ" footprint={Fp_U3} pinLabels={{ pin1: "CS_N", pin2: "DO", pin3: "WP_N", pin4: "GND", pin5: "DI", pin6: "CLK", pin7: "HOLD_N", pin8: "VCC", pin9: "EP" }} noConnect={["pin9"]} {...at("U3")} />
    <chip name="U4" manufacturerPartNumber="USBLC6-2SC6" footprint={Fp_U4} pinLabels={{ pin1: "I_O1_1", pin2: "GND", pin3: "I_O2_3", pin4: "I_O2_4", pin5: "VBUS", pin6: "I_O1_6" }} {...at("U4")} />
    <chip name="U5" manufacturerPartNumber="TPD4E05U06DQAR" footprint={Fp_U5} pinLabels={{ pin1: "D1P", pin2: "D1N", pin3: "GND_3", pin4: "D2P", pin5: "D2N", pin6: "NC_D2N", pin7: "NC_D2P", pin8: "GND_8", pin9: "NC_D1N", pin10: "NC_D1P" }} {...at("U5")} />
    <chip name="U6" manufacturerPartNumber="TPD4E05U06DQAR" footprint={Fp_U6} pinLabels={{ pin1: "D1P", pin2: "D1N", pin3: "GND_3", pin4: "D2P", pin5: "D2N", pin6: "NC_D2N", pin7: "NC_D2P", pin8: "GND_8", pin9: "NC_D1N", pin10: "NC_D1P" }} {...at("U6")} />
    <chip name="Y1" footprint={Fp_Y1} pinLabels={{ pin2: "G_2", pin4: "G_4" }} {...at("Y1")} />
    <inductor name="L1" inductance="4.7uH" footprint={Fp_L1} {...at("L1")} />
    <inductor name="L2" inductance="2.2uH" manufacturerPartNumber="XAL4020-222MEB" footprint={Fp_L2} {...at("L2")} />
    <chip name="D1" footprint={Fp_D1} pinLabels={{ pin1: "K", pin2: "A" }} {...at("D1")} />
    <resistor name="R1" resistance="12k" footprint={Fp_R1} {...at("R1")} />
    <resistor name="R2" resistance="100k" footprint={Fp_R2} {...at("R2")} />
    <resistor name="R3" resistance="10k" footprint={Fp_R3} {...at("R3")} />
    <resistor name="R4" resistance="1k" footprint={Fp_R4} {...at("R4")} />
    <resistor name="R5" resistance="10k" footprint={Fp_R5} {...at("R5")} />
    <resistor name="R6" resistance="20k" footprint={Fp_R6} {...at("R6")} />
    <resistor name="R7" resistance="5.1k" footprint={Fp_R7} {...at("R7")} />
    <resistor name="R8" resistance="5.1k" footprint={Fp_R8} {...at("R8")} />
    <resistor name="R9" resistance="10k" footprint={Fp_R9} {...at("R9")} />
    <resistor name="R10" resistance="33.2k" footprint={Fp_R10} {...at("R10")} />
    <resistor name="R11" resistance="10k" footprint={Fp_R11} {...at("R11")} />
    <resistor name="R12" resistance="10k" footprint={Fp_R12} {...at("R12")} />
    <capacitor name="C1" capacitance="18pF" footprint={Fp_C1} {...at("C1")} />
    <capacitor name="C2" capacitance="18pF" footprint={Fp_C2} {...at("C2")} />
    <capacitor name="C3" capacitance="2.2uF" footprint={Fp_C3} {...at("C3")} />
    <capacitor name="C4" capacitance="100nF" footprint={Fp_C4} {...at("C4")} />
    <capacitor name="C5" capacitance="10uF" footprint={Fp_C5} {...at("C5")} />
    <capacitor name="C6" capacitance="100nF" footprint={Fp_C6} {...at("C6")} />
    <capacitor name="C7" capacitance="100nF" footprint={Fp_C7} {...at("C7")} />
    <capacitor name="C8" capacitance="22uF" footprint={Fp_C8} {...at("C8")} />
    <capacitor name="C9" capacitance="100nF" footprint={Fp_C9} {...at("C9")} />
    <capacitor name="C10" capacitance="100nF" footprint={Fp_C10} {...at("C10")} />
    <capacitor name="C11" capacitance="100nF" footprint={Fp_C11} {...at("C11")} />
    <capacitor name="C12" capacitance="100nF" footprint={Fp_C12} {...at("C12")} />
    <capacitor name="C13" capacitance="100nF" footprint={Fp_C13} {...at("C13")} />
    <capacitor name="C14" capacitance="100nF" footprint={Fp_C14} {...at("C14")} />
    <capacitor name="C15" capacitance="1uF" footprint={Fp_C15} {...at("C15")} />
    <capacitor name="C16" capacitance="100nF" footprint={Fp_C16} {...at("C16")} />
    <capacitor name="C17" capacitance="100nF" footprint={Fp_C17} {...at("C17")} />
    <capacitor name="C18" capacitance="100nF" footprint={Fp_C18} {...at("C18")} />
    <capacitor name="C19" capacitance="100nF" footprint={Fp_C19} {...at("C19")} />
    <capacitor name="C20" capacitance="100nF" footprint={Fp_C20} {...at("C20")} />
    <capacitor name="C21" capacitance="100nF" footprint={Fp_C21} {...at("C21")} />
    <capacitor name="C22" capacitance="100nF" footprint={Fp_C22} {...at("C22")} />
    <capacitor name="C23" capacitance="220nF" footprint={Fp_C23} {...at("C23")} />
    <capacitor name="C24" capacitance="220nF" footprint={Fp_C24} {...at("C24")} />
    <capacitor name="C25" capacitance="10uF" footprint={Fp_C25} {...at("C25")} />
    <capacitor name="C26" capacitance="10uF" footprint={Fp_C26} {...at("C26")} />
    <capacitor name="C27" capacitance="10uF" footprint={Fp_C27} {...at("C27")} />
    <capacitor name="C28" capacitance="100nF" footprint={Fp_C28} {...at("C28")} />
    <capacitor name="C29" capacitance="100nF" footprint={Fp_C29} {...at("C29")} />
    <capacitor name="C30" capacitance="22uF" footprint={Fp_C30} {...at("C30")} />
    <capacitor name="C31" capacitance="22uF" footprint={Fp_C31} {...at("C31")} />
    <capacitor name="C32" capacitance="22uF" footprint={Fp_C32} {...at("C32")} />
    <capacitor name="C33" capacitance="100nF" footprint={Fp_C33} {...at("C33")} />

    <net name="GND" />
    <net name="VBUS" nominalTraceWidth="0.3mm" />
    <net name="V3V3" nominalTraceWidth="0.3mm" />
    <net name="V1V0" nominalTraceWidth="0.3mm" />
    <net name="LXO" nominalTraceWidth="0.3mm" />
    <net name="AVDD33" />
    <net name="SW" nominalTraceWidth="0.3mm" />
    <net name="BST" />
    <net name="FB" />
    <net name="EN" />
    <net name="USB_D_P" nominalTraceWidth="0.19mm" />
    <net name="USB_D_N" nominalTraceWidth="0.19mm" />
    <net name="USB_TX1_P" nominalTraceWidth="0.19mm" />
    <net name="USB_TX1_N" nominalTraceWidth="0.19mm" />
    <net name="USB_TX1C_P" nominalTraceWidth="0.19mm" />
    <net name="USB_TX1C_N" nominalTraceWidth="0.19mm" />
    <net name="USB_RX1_P" nominalTraceWidth="0.19mm" />
    <net name="USB_RX1_N" nominalTraceWidth="0.19mm" />
    <net name="USB_TX2_P" nominalTraceWidth="0.19mm" />
    <net name="USB_TX2_N" nominalTraceWidth="0.19mm" />
    <net name="USB_TX2C_P" nominalTraceWidth="0.19mm" />
    <net name="USB_TX2C_N" nominalTraceWidth="0.19mm" />
    <net name="USB_RX2_P" nominalTraceWidth="0.19mm" />
    <net name="USB_RX2_N" nominalTraceWidth="0.19mm" />
    <net name="PCIE_TX_P" nominalTraceWidth="0.23mm" />
    <net name="PCIE_TX_N" nominalTraceWidth="0.23mm" />
    <net name="PCIE_TXC_P" nominalTraceWidth="0.23mm" />
    <net name="PCIE_TXC_N" nominalTraceWidth="0.23mm" />
    <net name="PCIE_RX_P" nominalTraceWidth="0.23mm" />
    <net name="PCIE_RX_N" nominalTraceWidth="0.23mm" />
    <net name="PCIE_CLK_P" nominalTraceWidth="0.23mm" />
    <net name="PCIE_CLK_N" nominalTraceWidth="0.23mm" />
    <net name="PERST_N" />
    <net name="CLKREQ_N" />
    <net name="CC1" />
    <net name="CC2" />
    <net name="VBUS_DET" />
    <net name="RST" />
    <net name="REXT" />
    <net name="XIN" />
    <net name="XOUT" />
    <net name="SPI_CS_N" />
    <net name="SPI_SO" />
    <net name="SPI_SI" />
    <net name="SPI_SCK" />
    <net name="LED_A" />
    <net name="LED_K" />

    <trace from=".J1 > .pin1" to="net.GND" />
    <trace from=".J1 > .pin12" to="net.GND" />
    <trace from=".J1 > .pin13" to="net.GND" />
    <trace from=".J1 > .pin24" to="net.GND" />
    <trace from=".J1 > .pin25" to="net.GND" />
    <trace from=".J1 > .pin26" to="net.GND" />
    <trace from=".J1 > .pin27" to="net.GND" />
    <trace from=".J1 > .pin28" to="net.GND" />
    <trace from=".J1 > .pin29" to="net.GND" />
    <trace from=".J1 > .pin30" to="net.GND" />
    <trace from=".J1 > .pin31" to="net.GND" />
    <trace from=".J1 > .pin32" to="net.GND" />
    <trace from=".J2 > .pin1" to="net.GND" />
    <trace from=".J2 > .pin3" to="net.GND" />
    <trace from=".J2 > .pin9" to="net.GND" />
    <trace from=".J2 > .pin15" to="net.GND" />
    <trace from=".J2 > .pin21" to="net.GND" />
    <trace from=".J2 > .pin27" to="net.GND" />
    <trace from=".J2 > .pin33" to="net.GND" />
    <trace from=".J2 > .pin39" to="net.GND" />
    <trace from=".J2 > .pin45" to="net.GND" />
    <trace from=".J2 > .pin51" to="net.GND" />
    <trace from=".J2 > .pin57" to="net.GND" />
    <trace from=".J2 > .pin71" to="net.GND" />
    <trace from=".J2 > .pin73" to="net.GND" />
    <trace from=".J2 > .pin75" to="net.GND" />
    <trace from=".J2 > .pin76" to="net.GND" />
    <trace from=".J2 > .pin77" to="net.GND" />
    <trace from=".H1 > .pin1" to="net.GND" />
    <trace from=".U1 > .pin63" to="net.GND" />
    <trace from=".U1 > .pin65" to="net.GND" />
    <trace from=".U1 > .pin60" to="net.GND" />
    <trace from=".R1 > .pin2" to="net.GND" />
    <trace from=".C3 > .pin2" to="net.GND" />
    <trace from=".C4 > .pin2" to="net.GND" />
    <trace from=".C5 > .pin2" to="net.GND" />
    <trace from=".C6 > .pin2" to="net.GND" />
    <trace from=".C7 > .pin2" to="net.GND" />
    <trace from=".C8 > .pin2" to="net.GND" />
    <trace from=".C9 > .pin2" to="net.GND" />
    <trace from=".C10 > .pin2" to="net.GND" />
    <trace from=".C11 > .pin2" to="net.GND" />
    <trace from=".C12 > .pin2" to="net.GND" />
    <trace from=".C13 > .pin2" to="net.GND" />
    <trace from=".C14 > .pin2" to="net.GND" />
    <trace from=".C15 > .pin2" to="net.GND" />
    <trace from=".C16 > .pin2" to="net.GND" />
    <trace from=".C17 > .pin2" to="net.GND" />
    <trace from=".C18 > .pin2" to="net.GND" />
    <trace from=".C1 > .pin2" to="net.GND" />
    <trace from=".C2 > .pin2" to="net.GND" />
    <trace from=".Y1 > .pin2" to="net.GND" />
    <trace from=".Y1 > .pin4" to="net.GND" />
    <trace from=".U3 > .pin4" to="net.GND" />
    <trace from=".U4 > .pin2" to="net.GND" />
    <trace from=".U5 > .pin3" to="net.GND" />
    <trace from=".U5 > .pin8" to="net.GND" />
    <trace from=".U6 > .pin3" to="net.GND" />
    <trace from=".U6 > .pin8" to="net.GND" />
    <trace from=".R6 > .pin2" to="net.GND" />
    <trace from=".R7 > .pin2" to="net.GND" />
    <trace from=".R8 > .pin2" to="net.GND" />
    <trace from=".R11 > .pin2" to="net.GND" />
    <trace from=".U2 > .pin1" to="net.GND" />
    <trace from=".C25 > .pin2" to="net.GND" />
    <trace from=".C26 > .pin2" to="net.GND" />
    <trace from=".C27 > .pin2" to="net.GND" />
    <trace from=".C28 > .pin2" to="net.GND" />
    <trace from=".C30 > .pin2" to="net.GND" />
    <trace from=".C31 > .pin2" to="net.GND" />
    <trace from=".C32 > .pin2" to="net.GND" />
    <trace from=".C33 > .pin2" to="net.GND" />
    <trace from=".J1 > .pin4" to="net.VBUS" />
    <trace from=".J1 > .pin9" to="net.VBUS" />
    <trace from=".J1 > .pin16" to="net.VBUS" />
    <trace from=".J1 > .pin21" to="net.VBUS" />
    <trace from=".U4 > .pin5" to="net.VBUS" />
    <trace from=".C25 > .pin1" to="net.VBUS" />
    <trace from=".U1 > .pin1" to="net.VBUS" />
    <trace from=".U1 > .pin16" to="net.VBUS" />
    <trace from=".C5 > .pin1" to="net.VBUS" />
    <trace from=".C6 > .pin1" to="net.VBUS" />
    <trace from=".C7 > .pin1" to="net.VBUS" />
    <trace from=".R5 > .pin1" to="net.VBUS" />
    <trace from=".U2 > .pin3" to="net.VBUS" />
    <trace from=".C26 > .pin1" to="net.VBUS" />
    <trace from=".C27 > .pin1" to="net.VBUS" />
    <trace from=".C28 > .pin1" to="net.VBUS" />
    <trace from=".R12 > .pin1" to="net.VBUS" />
    <trace from=".L2 > .pin2" to="net.V3V3" />
    <trace from=".C30 > .pin1" to="net.V3V3" />
    <trace from=".C31 > .pin1" to="net.V3V3" />
    <trace from=".R10 > .pin1" to="net.V3V3" />
    <trace from=".J2 > .pin2" to="net.V3V3" />
    <trace from=".J2 > .pin4" to="net.V3V3" />
    <trace from=".J2 > .pin12" to="net.V3V3" />
    <trace from=".J2 > .pin14" to="net.V3V3" />
    <trace from=".J2 > .pin16" to="net.V3V3" />
    <trace from=".J2 > .pin18" to="net.V3V3" />
    <trace from=".J2 > .pin70" to="net.V3V3" />
    <trace from=".J2 > .pin72" to="net.V3V3" />
    <trace from=".J2 > .pin74" to="net.V3V3" />
    <trace from=".C32 > .pin1" to="net.V3V3" />
    <trace from=".C33 > .pin1" to="net.V3V3" />
    <trace from=".U3 > .pin8" to="net.V3V3" />
    <trace from=".U3 > .pin3" to="net.V3V3" />
    <trace from=".U3 > .pin7" to="net.V3V3" />
    <trace from=".C4 > .pin1" to="net.V3V3" />
    <trace from=".R3 > .pin1" to="net.V3V3" />
    <trace from=".R9 > .pin1" to="net.V3V3" />
    <trace from=".R4 > .pin1" to="net.V3V3" />
    <trace from=".R2 > .pin1" to="net.V3V3" />
    <trace from=".U1 > .pin6" to="net.V3V3" />
    <trace from=".U1 > .pin11" to="net.V3V3" />
    <trace from=".U1 > .pin32" to="net.V3V3" />
    <trace from=".U1 > .pin56" to="net.V3V3" />
    <trace from=".U1 > .pin52" to="net.V3V3" />
    <trace from=".C16 > .pin1" to="net.V3V3" />
    <trace from=".C17 > .pin1" to="net.V3V3" />
    <trace from=".C18 > .pin1" to="net.V3V3" />
    <trace from=".L1 > .pin2" to="net.V1V0" />
    <trace from=".C8 > .pin1" to="net.V1V0" />
    <trace from=".U1 > .pin2" to="net.V1V0" />
    <trace from=".U1 > .pin31" to="net.V1V0" />
    <trace from=".U1 > .pin53" to="net.V1V0" />
    <trace from=".U1 > .pin20" to="net.V1V0" />
    <trace from=".U1 > .pin25" to="net.V1V0" />
    <trace from=".U1 > .pin30" to="net.V1V0" />
    <trace from=".U1 > .pin33" to="net.V1V0" />
    <trace from=".U1 > .pin36" to="net.V1V0" />
    <trace from=".U1 > .pin40" to="net.V1V0" />
    <trace from=".U1 > .pin43" to="net.V1V0" />
    <trace from=".U1 > .pin46" to="net.V1V0" />
    <trace from=".U1 > .pin49" to="net.V1V0" />
    <trace from=".C9 > .pin1" to="net.V1V0" />
    <trace from=".C10 > .pin1" to="net.V1V0" />
    <trace from=".C11 > .pin1" to="net.V1V0" />
    <trace from=".C12 > .pin1" to="net.V1V0" />
    <trace from=".C13 > .pin1" to="net.V1V0" />
    <trace from=".C14 > .pin1" to="net.V1V0" />
    <trace from=".U1 > .pin64" to="net.LXO" />
    <trace from=".L1 > .pin1" to="net.LXO" />
    <trace from=".U1 > .pin19" to="net.AVDD33" />
    <trace from=".C15 > .pin1" to="net.AVDD33" />
    <trace from=".U2 > .pin2" to="net.SW" />
    <trace from=".L2 > .pin1" to="net.SW" />
    <trace from=".C29 > .pin2" to="net.SW" />
    <trace from=".U2 > .pin6" to="net.BST" />
    <trace from=".C29 > .pin1" to="net.BST" />
    <trace from=".U2 > .pin4" to="net.FB" />
    <trace from=".R10 > .pin2" to="net.FB" />
    <trace from=".R11 > .pin1" to="net.FB" />
    <trace from=".U2 > .pin5" to="net.EN" />
    <trace from=".R12 > .pin2" to="net.EN" />
    <trace from=".J1 > .pin6" to="net.USB_D_P" />
    <trace from=".J1 > .pin18" to="net.USB_D_P" />
    <trace from=".U4 > .pin1" to="net.USB_D_P" />
    <trace from=".U4 > .pin6" to="net.USB_D_P" />
    <trace from=".U1 > .pin18" to="net.USB_D_P" />
    <trace from=".J1 > .pin7" to="net.USB_D_N" />
    <trace from=".J1 > .pin19" to="net.USB_D_N" />
    <trace from=".U4 > .pin3" to="net.USB_D_N" />
    <trace from=".U4 > .pin4" to="net.USB_D_N" />
    <trace from=".U1 > .pin17" to="net.USB_D_N" />
    <trace from=".U1 > .pin21" to="net.USB_TX1_P" />
    <trace from=".C19 > .pin1" to="net.USB_TX1_P" />
    <trace from=".U1 > .pin22" to="net.USB_TX1_N" />
    <trace from=".C20 > .pin1" to="net.USB_TX1_N" />
    <trace from=".C19 > .pin2" to="net.USB_TX1C_P" />
    <trace from=".U5 > .pin1" to="net.USB_TX1C_P" />
    <trace from=".U5 > .pin10" to="net.USB_TX1C_P" />
    <trace from=".J1 > .pin2" to="net.USB_TX1C_P" />
    <trace from=".C20 > .pin2" to="net.USB_TX1C_N" />
    <trace from=".U5 > .pin2" to="net.USB_TX1C_N" />
    <trace from=".U5 > .pin9" to="net.USB_TX1C_N" />
    <trace from=".J1 > .pin3" to="net.USB_TX1C_N" />
    <trace from=".J1 > .pin23" to="net.USB_RX1_P" />
    <trace from=".U5 > .pin4" to="net.USB_RX1_P" />
    <trace from=".U5 > .pin7" to="net.USB_RX1_P" />
    <trace from=".U1 > .pin26" to="net.USB_RX1_P" />
    <trace from=".J1 > .pin22" to="net.USB_RX1_N" />
    <trace from=".U5 > .pin5" to="net.USB_RX1_N" />
    <trace from=".U5 > .pin6" to="net.USB_RX1_N" />
    <trace from=".U1 > .pin27" to="net.USB_RX1_N" />
    <trace from=".U1 > .pin24" to="net.USB_TX2_P" />
    <trace from=".C21 > .pin1" to="net.USB_TX2_P" />
    <trace from=".U1 > .pin23" to="net.USB_TX2_N" />
    <trace from=".C22 > .pin1" to="net.USB_TX2_N" />
    <trace from=".C21 > .pin2" to="net.USB_TX2C_P" />
    <trace from=".U6 > .pin1" to="net.USB_TX2C_P" />
    <trace from=".U6 > .pin10" to="net.USB_TX2C_P" />
    <trace from=".J1 > .pin14" to="net.USB_TX2C_P" />
    <trace from=".C22 > .pin2" to="net.USB_TX2C_N" />
    <trace from=".U6 > .pin2" to="net.USB_TX2C_N" />
    <trace from=".U6 > .pin9" to="net.USB_TX2C_N" />
    <trace from=".J1 > .pin15" to="net.USB_TX2C_N" />
    <trace from=".J1 > .pin11" to="net.USB_RX2_P" />
    <trace from=".U6 > .pin4" to="net.USB_RX2_P" />
    <trace from=".U6 > .pin7" to="net.USB_RX2_P" />
    <trace from=".U1 > .pin29" to="net.USB_RX2_P" />
    <trace from=".J1 > .pin10" to="net.USB_RX2_N" />
    <trace from=".U6 > .pin5" to="net.USB_RX2_N" />
    <trace from=".U6 > .pin6" to="net.USB_RX2_N" />
    <trace from=".U1 > .pin28" to="net.USB_RX2_N" />
    <trace from=".U1 > .pin45" to="net.PCIE_TX_P" />
    <trace from=".C23 > .pin1" to="net.PCIE_TX_P" />
    <trace from=".U1 > .pin44" to="net.PCIE_TX_N" />
    <trace from=".C24 > .pin1" to="net.PCIE_TX_N" />
    <trace from=".C23 > .pin2" to="net.PCIE_TXC_P" />
    <trace from=".J2 > .pin49" to="net.PCIE_TXC_P" />
    <trace from=".C24 > .pin2" to="net.PCIE_TXC_N" />
    <trace from=".J2 > .pin47" to="net.PCIE_TXC_N" />
    <trace from=".J2 > .pin43" to="net.PCIE_RX_P" />
    <trace from=".U1 > .pin42" to="net.PCIE_RX_P" />
    <trace from=".J2 > .pin41" to="net.PCIE_RX_N" />
    <trace from=".U1 > .pin41" to="net.PCIE_RX_N" />
    <trace from=".U1 > .pin48" to="net.PCIE_CLK_P" />
    <trace from=".J2 > .pin55" to="net.PCIE_CLK_P" />
    <trace from=".U1 > .pin47" to="net.PCIE_CLK_N" />
    <trace from=".J2 > .pin53" to="net.PCIE_CLK_N" />
    <trace from=".U1 > .pin54" to="net.PERST_N" />
    <trace from=".J2 > .pin50" to="net.PERST_N" />
    <trace from=".U1 > .pin55" to="net.CLKREQ_N" />
    <trace from=".J2 > .pin52" to="net.CLKREQ_N" />
    <trace from=".R9 > .pin2" to="net.CLKREQ_N" />
    <trace from=".J1 > .pin5" to="net.CC1" />
    <trace from=".U1 > .pin62" to="net.CC1" />
    <trace from=".R7 > .pin1" to="net.CC1" />
    <trace from=".J1 > .pin17" to="net.CC2" />
    <trace from=".U1 > .pin61" to="net.CC2" />
    <trace from=".R8 > .pin1" to="net.CC2" />
    <trace from=".U1 > .pin10" to="net.VBUS_DET" />
    <trace from=".R5 > .pin2" to="net.VBUS_DET" />
    <trace from=".R6 > .pin1" to="net.VBUS_DET" />
    <trace from=".U1 > .pin15" to="net.RST" />
    <trace from=".R2 > .pin2" to="net.RST" />
    <trace from=".C3 > .pin1" to="net.RST" />
    <trace from=".U1 > .pin39" to="net.REXT" />
    <trace from=".R1 > .pin1" to="net.REXT" />
    <trace from=".U1 > .pin50" to="net.XIN" />
    <trace from=".Y1 > .pin1" to="net.XIN" />
    <trace from=".C1 > .pin1" to="net.XIN" />
    <trace from=".U1 > .pin51" to="net.XOUT" />
    <trace from=".Y1 > .pin3" to="net.XOUT" />
    <trace from=".C2 > .pin1" to="net.XOUT" />
    <trace from=".U1 > .pin7" to="net.SPI_CS_N" />
    <trace from=".U3 > .pin1" to="net.SPI_CS_N" />
    <trace from=".R3 > .pin2" to="net.SPI_CS_N" />
    <trace from=".U1 > .pin3" to="net.SPI_SO" />
    <trace from=".U3 > .pin2" to="net.SPI_SO" />
    <trace from=".U1 > .pin5" to="net.SPI_SI" />
    <trace from=".U3 > .pin5" to="net.SPI_SI" />
    <trace from=".U1 > .pin4" to="net.SPI_SCK" />
    <trace from=".U3 > .pin6" to="net.SPI_SCK" />
    <trace from=".R4 > .pin2" to="net.LED_A" />
    <trace from=".D1 > .pin2" to="net.LED_A" />
    <trace from=".D1 > .pin1" to="net.LED_K" />
    <trace from=".U1 > .pin8" to="net.LED_K" />

    <Layout />

    {/* keep-out 'under the SSD': no part may lie in this area (design.json board.keepouts); tracks, vias and pours may */}
    <pcbnotepath strokeWidth="0.1mm" route={[{ x: -22.9, y: -11.65 }, { x: 52.5, y: -11.65 }, { x: 52.5, y: -2.7 }, { x: 49.3, y: -2.7 }, { x: 49.3, y: 2.7 }, { x: 52.5, y: 2.7 }, { x: 52.5, y: 11.65 }, { x: -22.9, y: 11.65 }, { x: -22.9, y: -11.65 }]} />
    <pcbnotetext pcbX="-0.2mm" pcbY="0mm" fontSize="1mm" text="keep-out: under the SSD (no parts)" />
  </board>
)
