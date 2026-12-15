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
  >
    <connector name="J1" manufacturerPartNumber="C-ARA1-AK512" footprint={Fp_J1} pinLabels={{ pin1: "A1_GND", pin2: "A2_TX1P", pin3: "A3_TX1N", pin4: "A4_VBUS", pin5: "A5_CC1", pin6: "A6_DP", pin7: "A7_DN", pin8: "A8_SBU1", pin9: "A9_VBUS", pin10: "A10_RX2N", pin11: "A11_RX2P", pin12: "A12_GND", pin13: "B1_GND", pin14: "B2_TX2P", pin15: "B3_TX2N", pin16: "B4_VBUS", pin17: "B5_CC2", pin18: "B6_DP", pin19: "B7_DN", pin20: "B8_SBU2", pin21: "B9_VBUS", pin22: "B10_RX1N", pin23: "B11_RX1P", pin24: "B12_GND", pin25: "SH_SHIELD_25", pin26: "SH_SHIELD_26", pin27: "SH_SHIELD_27", pin28: "SH_SHIELD_28", pin29: "SH_SHIELD_29", pin30: "SH_SHIELD_30", pin31: "SH_SHIELD_31", pin32: "SH_SHIELD_32" }} noConnect={["pin8", "pin20"]} pcbX="-49.75mm" pcbY="0mm" pcbRotation={270} allowOffBoard />
    <connector name="J2" footprint={Fp_J2} pinLabels={{ pin1: "GND_1", pin2: "P3_3V_2", pin3: "GND_3", pin4: "P3_3V_4", pin5: "PETn3", pin6: "N_C_6", pin7: "PETp3", pin8: "N_C_8", pin9: "GND_9", pin10: "DAS_DSS", pin11: "PERn3", pin12: "P3_3V_12", pin13: "PERp3", pin14: "P3_3V_14", pin15: "GND_15", pin16: "P3_3V_16", pin17: "PETn2", pin18: "P3_3V_18", pin19: "PETp2", pin20: "N_C_20", pin21: "GND_21", pin22: "N_C_22", pin23: "PERn2", pin24: "N_C_24", pin25: "PERp2", pin26: "N_C_26", pin27: "GND_27", pin28: "N_C_28", pin29: "PETn1", pin30: "N_C_30", pin31: "PETp1", pin32: "N_C_32", pin33: "GND_33", pin34: "N_C_34", pin35: "PERn1", pin36: "N_C_36", pin37: "PERp1", pin38: "DEVSLP", pin39: "GND_39", pin40: "SMB_CLK", pin41: "PERn0", pin42: "SMB_DATA", pin43: "PERp0", pin44: "ALERT", pin45: "GND_45", pin46: "N_C_46", pin47: "PETn0", pin48: "N_C_48", pin49: "PETp0", pin50: "PERST", pin51: "GND_51", pin52: "CLKREQ", pin53: "REFCLKn", pin54: "PEWAKE", pin55: "REFCLKp", pin56: "MFG_DATA", pin57: "GND_57", pin58: "MFG_CLK", pin67: "N_C_67", pin68: "SUSCLK", pin69: "PEDET", pin70: "P3_3V_70", pin71: "GND_71", pin72: "P3_3V_72", pin73: "GND_73", pin74: "P3_3V_74", pin75: "GND_75", pin76: "TAB_76", pin77: "TAB_77" }} noConnect={["pin5", "pin6", "pin7", "pin8", "pin10", "pin11", "pin13", "pin17", "pin19", "pin20", "pin22", "pin23", "pin24", "pin25", "pin26", "pin28", "pin29", "pin30", "pin31", "pin32", "pin34", "pin35", "pin36", "pin37", "pin38", "pin40", "pin42", "pin44", "pin46", "pin48", "pin54", "pin56", "pin58", "pin67", "pin68", "pin69"]} pcbX="-27.75mm" pcbY="0mm" pcbRotation={90} />
    <chip name="H1" footprint={Fp_H1} pcbX="52mm" pcbY="0mm" pcbRotation={0} />
    <chip name="U1" manufacturerPartNumber="JMS583" footprint={Fp_U1} pinLabels={{ pin1: "VDDREG", pin2: "VCCK_2", pin3: "GPIO0_SPI_SO", pin4: "GPIO1_SPI_SCK", pin5: "GPIO2_SPI_SI", pin6: "VCCO_6", pin7: "GPIO3_SPI_CE", pin8: "GPIO4_LED", pin9: "GPIO5", pin10: "GPIO6_VBUS_DET", pin11: "VCCO_11", pin12: "GPIO7", pin13: "UAO_GPIO8", pin14: "UAI_GPIO9", pin15: "RST", pin16: "VBUS", pin17: "DM", pin18: "DP", pin19: "AVDD33", pin20: "U_AVDDL_20", pin21: "U_TXP1", pin22: "U_TXN1", pin23: "U_TXN2", pin24: "U_TXP2", pin25: "U_AVDDL_25", pin26: "U_RXP1", pin27: "U_RXN1", pin28: "U_RXN2", pin29: "U_RXP2", pin30: "U_AVDDL_30", pin31: "VCCK_31", pin32: "VCCO_32", pin33: "P_AVDDL_33", pin34: "P_RXN1", pin35: "P_RXP1", pin36: "P_AVDDL_36", pin37: "P_TXN1", pin38: "P_TXP1", pin39: "REXT", pin40: "P_AVDDL_40", pin41: "P_RXN0", pin42: "P_RXP0", pin43: "P_AVDDL_43", pin44: "P_TXN0", pin45: "P_TXP0", pin46: "C_AVDDL", pin47: "P_CLKN", pin48: "P_CLKP", pin49: "P_AVDDL_49", pin50: "XIN", pin51: "XOUT", pin52: "XAVDDH", pin53: "VCCK_53", pin54: "P_RSTN", pin55: "P_CLKREQN", pin56: "VCCO_56", pin57: "GPIO12", pin58: "MODE0_GPIO11", pin59: "MODE1_GPIO10", pin60: "TME", pin61: "CC2", pin62: "CC1", pin63: "GND", pin64: "LXO", pin65: "EPAD" }} noConnect={["pin9", "pin12", "pin13", "pin14", "pin34", "pin35", "pin37", "pin38", "pin57", "pin58", "pin59"]} />
    <chip name="U2" manufacturerPartNumber="TPS563201DDCR" footprint={Fp_U2} pinLabels={{ pin1: "GND", pin2: "SW", pin3: "VIN", pin4: "VFB", pin5: "EN", pin6: "VBST" }} />
    <chip name="U3" manufacturerPartNumber="W25Q16JVUXIQ" footprint={Fp_U3} pinLabels={{ pin1: "CS_N", pin2: "DO", pin3: "WP_N", pin4: "GND", pin5: "DI", pin6: "CLK", pin7: "HOLD_N", pin8: "VCC", pin9: "EP" }} noConnect={["pin9"]} />
    <chip name="U4" manufacturerPartNumber="USBLC6-2SC6" footprint={Fp_U4} pinLabels={{ pin1: "I_O1_1", pin2: "GND", pin3: "I_O2_3", pin4: "I_O2_4", pin5: "VBUS", pin6: "I_O1_6" }} />
    <chip name="U5" manufacturerPartNumber="TPD4E05U06DQAR" footprint={Fp_U5} pinLabels={{ pin1: "D1P", pin2: "D1N", pin3: "GND_3", pin4: "D2P", pin5: "D2N", pin6: "NC_D2N", pin7: "NC_D2P", pin8: "GND_8", pin9: "NC_D1N", pin10: "NC_D1P" }} />
    <chip name="U6" manufacturerPartNumber="TPD4E05U06DQAR" footprint={Fp_U6} pinLabels={{ pin1: "D1P", pin2: "D1N", pin3: "GND_3", pin4: "D2P", pin5: "D2N", pin6: "NC_D2N", pin7: "NC_D2P", pin8: "GND_8", pin9: "NC_D1N", pin10: "NC_D1P" }} />
    <chip name="Y1" footprint={Fp_Y1} pinLabels={{ pin2: "G_2", pin4: "G_4" }} />
    <inductor name="L1" inductance="4.7uH" footprint={Fp_L1} />
    <inductor name="L2" inductance="2.2uH" manufacturerPartNumber="XAL4020-222MEB" footprint={Fp_L2} />
    <chip name="D1" footprint={Fp_D1} pinLabels={{ pin1: "K", pin2: "A" }} />
    <resistor name="R1" resistance="12k" footprint={Fp_R1} />
    <resistor name="R2" resistance="100k" footprint={Fp_R2} />
    <resistor name="R3" resistance="10k" footprint={Fp_R3} />
    <resistor name="R4" resistance="1k" footprint={Fp_R4} />
    <resistor name="R5" resistance="10k" footprint={Fp_R5} />
    <resistor name="R6" resistance="20k" footprint={Fp_R6} />
    <resistor name="R7" resistance="5.1k" footprint={Fp_R7} />
    <resistor name="R8" resistance="5.1k" footprint={Fp_R8} />
    <resistor name="R9" resistance="10k" footprint={Fp_R9} />
    <resistor name="R10" resistance="33.2k" footprint={Fp_R10} />
    <resistor name="R11" resistance="10k" footprint={Fp_R11} />
    <resistor name="R12" resistance="10k" footprint={Fp_R12} />
    <capacitor name="C1" capacitance="18pF" footprint={Fp_C1} />
    <capacitor name="C2" capacitance="18pF" footprint={Fp_C2} />
    <capacitor name="C3" capacitance="2.2uF" footprint={Fp_C3} />
    <capacitor name="C4" capacitance="100nF" footprint={Fp_C4} />
    <capacitor name="C5" capacitance="10uF" footprint={Fp_C5} />
    <capacitor name="C6" capacitance="100nF" footprint={Fp_C6} />
    <capacitor name="C7" capacitance="100nF" footprint={Fp_C7} />
    <capacitor name="C8" capacitance="22uF" footprint={Fp_C8} />
    <capacitor name="C9" capacitance="100nF" footprint={Fp_C9} />
    <capacitor name="C10" capacitance="100nF" footprint={Fp_C10} />
    <capacitor name="C11" capacitance="100nF" footprint={Fp_C11} />
    <capacitor name="C12" capacitance="100nF" footprint={Fp_C12} />
    <capacitor name="C13" capacitance="100nF" footprint={Fp_C13} />
    <capacitor name="C14" capacitance="100nF" footprint={Fp_C14} />
    <capacitor name="C15" capacitance="1uF" footprint={Fp_C15} />
    <capacitor name="C16" capacitance="100nF" footprint={Fp_C16} />
    <capacitor name="C17" capacitance="100nF" footprint={Fp_C17} />
    <capacitor name="C18" capacitance="100nF" footprint={Fp_C18} />
    <capacitor name="C19" capacitance="100nF" footprint={Fp_C19} />
    <capacitor name="C20" capacitance="100nF" footprint={Fp_C20} />
    <capacitor name="C21" capacitance="100nF" footprint={Fp_C21} />
    <capacitor name="C22" capacitance="100nF" footprint={Fp_C22} />
    <capacitor name="C23" capacitance="220nF" footprint={Fp_C23} />
    <capacitor name="C24" capacitance="220nF" footprint={Fp_C24} />
    <capacitor name="C25" capacitance="10uF" footprint={Fp_C25} />
    <capacitor name="C26" capacitance="10uF" footprint={Fp_C26} />
    <capacitor name="C27" capacitance="10uF" footprint={Fp_C27} />
    <capacitor name="C28" capacitance="100nF" footprint={Fp_C28} />
    <capacitor name="C29" capacitance="100nF" footprint={Fp_C29} />
    <capacitor name="C30" capacitance="22uF" footprint={Fp_C30} />
    <capacitor name="C31" capacitance="22uF" footprint={Fp_C31} />
    <capacitor name="C32" capacitance="22uF" footprint={Fp_C32} />
    <capacitor name="C33" capacitance="100nF" footprint={Fp_C33} />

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

    {/* keep-out 'under the SSD': no part may lie in this area (design.json board.keepouts); tracks, vias and pours may */}
    <pcbnotepath strokeWidth="0.1mm" route={[{ x: -22.9, y: -11.65 }, { x: 52.5, y: -11.65 }, { x: 52.5, y: -2.7 }, { x: 49.3, y: -2.7 }, { x: 49.3, y: 2.7 }, { x: 52.5, y: 2.7 }, { x: 52.5, y: 11.65 }, { x: -22.9, y: 11.65 }, { x: -22.9, y: -11.65 }]} />
    <pcbnotetext pcbX="-0.2mm" pcbY="0mm" fontSize="1mm" text="keep-out: under the SSD (no parts)" />
  </board>
)
