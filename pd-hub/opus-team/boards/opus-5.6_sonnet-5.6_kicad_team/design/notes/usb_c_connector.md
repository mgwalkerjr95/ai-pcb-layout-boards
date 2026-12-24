# UPDATE (lead): connector changed on all three ports
HRO TYPE-C-31-M-04 is drawn for a 1.0 mm board; its 1.3 mm row-B pins end inside a 1.6 mm board. Replaced by **Amphenol 12401832E402A**, LCSC C464604
(stock 4734): same body, BOTH ROWS SMT, 1.3 mm shell tabs. Footprint `hub_data:USB_C_Amphenol_12401832E402A` (design/tools/mk_usbc.py, from the drawing;
identical to KiCad's Amphenol 12401610E4-2A land pattern). Local geometry, mouth toward +y:
* origin convention chosen so the old J positions stay valid. Board edge = local y +5.6; face overhangs the edge by 1.25 mm.
* A pads 0.3x0.7 at y=-3.40, x=-2.75..+2.75 (same x as before; 0.30 mm further into the board).
* B pads 0.3x0.7 at y=-1.70, x: B1 +2.5, B2 +2.0, B3 +1.5, B4 +1.0, B5 +0.5, B6 0, B7 -0.5, B8 -1.0, B9 -1.5, B10 -2.0, B11 -2.5, B12 -3.0.
* 1.0 mm copper window between the rows (y -3.05..-2.05) for the row-B vias; pegs (NPTH) at (-3.6,-2.74) dia 0.65 and (+3.6,-2.74) 0.95x0.65 oval.
* shell slots (+-4.13,-1.49) and (+-4.49,+4.46), pad 0.8x1.4.
Everything below about row B being through-hole and about the old geometry is obsolete.

# USB-C receptacle (J701 host, and BOTH PD ports) + ESD parts (DATA agent, verified)

## Connector
* HRO **TYPE-C-31-M-04**, LCSC **C129018** (stock ~2250, expand). 24P, right-angle top mount, 5.0 A, shell legs x4 (TH slots).
  Datasheet: https://datasheet.lcsc.com/datasheet/pdf/c25d4978cafd1404c08bb98baca46f59.pdf
* Row A = SMT pads on L1. Row B = through-hole (0.4 drill / 0.65 pad, staggered) so B-row SS pairs leave on L4 with no via and no stub.
* Symbol: **Connector:USB_C_Receptacle** (KiCad stock; pins A1..A12, B1..B12, SH)
* Footprint: **hub_data:USB_C_HRO_TYPE-C-31-M-04** (made from the HRO land-pattern drawing, checked against EasyEDA's)
* mfr="Korean Hroparts Elec", mpn="TYPE-C-31-M-04", lcsc="C129018"

Pin map (standard Type-C): A1/A12/B1/B12 GND; A4/A9/B4/B9 VBUS; A5 CC1; B5 CC2; A6/A7 D+/D- ; B6/B7 D+/D- ;
A8 SBU1; B8 SBU2; A2/A3 TX1+/-; B11/B10 RX1+/-; B2/B3 TX2+/-; A11/A10 RX2+/-; SH shell (4 slots + 4 small rear tab pads).

Geometry (footprint origin, y down, mouth toward +y, rot 0):
* connector front face / recommended board edge: y = **+5.63**; body back y = -4.24; body width 9.85; courtyard 10.4 x 10.4
* A pads centre y = -3.10 (0.3 x 0.9, x = -2.75 .. +2.75, 0.5 pitch, A1 at -x)
* B TH holes y = -1.89 (B1,B4,B6,B7,B9,B12) and -1.19 (B2,B3,B5,B8,B10,B11); B1 at +x (x = +2.8 .. -2.8)
* shell slots (+-4.12, -1.30) and (+-4.49, +3.10); NPTH 0.65 at (+-3.6, -2.54)

Escape: A-row pairs (TX1 = A2,A3; RX2 = A10,A11) leave toward the back (-y) on L1. B-row pairs (RX1 = B10,B11; TX2 = B2,B3)
leave on L4 from the TH pads, toward -y between the upper-row holes (0.95 mm gap), passing under the A pads. L3 under those
L4 runs must be solid GND (no power splits).
Assembly note: hybrid part; B pins are 1.3 mm long (do not protrude through 1.6 mm), soldered paste-in-hole (F.Paste is on them).

## ESD (use these everywhere on connector signals)
* TI **TPD4E05U06DQAR**, LCSC **C138714** (stock ~42k). 4 channels, 0.42-0.5 pF, VRWM 5.5 V, flow-through.
  Symbol **Power_Protection:TPD4E05U06DQA**, footprint **Package_SON:USON-10_2.5x1.0mm_P0.5mm**.
  Pins: 1 D1+, 2 D1-, 4 D2+, 5 D2-, 3 and 8 GND. Pins 10, 9, 7, 6 are NC pads opposite 1, 2, 4, 5 (datasheet: "used for
  optional straight-through routing"): give them the SAME NET as the opposite pin (10=1, 9=2, 7=4, 6=5) so pairs pass straight
  through the part.
* Per USB-C port: 3 arrays = (A: TX1 + RX1), (B: TX2 + RX2), (C: D+, D-, and SBU1/SBU2 if SBU is used, else the two spare
  channels NC). On SS TX lines the array sits on the CONNECTOR side of the AC caps.
* VRWM is 5.5 V: do NOT put it on CC or VBUS of the PD ports (CC can be shorted to 20 V VBUS; use the TCPP03's CC protection,
  and a >=22 V TVS on VBUS).
