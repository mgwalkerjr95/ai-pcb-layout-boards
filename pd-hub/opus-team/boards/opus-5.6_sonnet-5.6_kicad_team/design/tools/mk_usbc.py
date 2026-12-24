#!/usr/bin/env python3
"""Footprint for Amphenol 12401832E402A (USB-C 24P, both rows SMT, 1.30 mm shell tabs), from the land pattern on sheet 2 of its drawing.
Datum C (locating pegs) is at local y=-2.74, so the A pads sit at y=-3.40 and the connector face at y=+6.85; the board edge is y=+5.60 (face overhangs 1.25 mm)."""
import os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); N="USB_C_Amphenol_12401832E402A"; C=-2.74
o=[f'(footprint "{N}" (version 20241229) (generator "fplib") (layer "F.Cu")',
 '(descr "USB Type-C receptacle 24P right-angle top mount, both rows SMT, 1.3 mm shell tabs, 5A, Amphenol 12401832E402A LCSC C464604")',
 '(property "Reference" "REF**" (at 0 1 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
 f'(property "Value" "{N}" (at 0 8 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
 '(property "Datasheet" "https://datasheet.lcsc.com/datasheet/pdf/8b6888d7b6a4bb99075df1bfa86f711b.pdf" (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1 1) (thickness 0.15))))','(attr smd)']
def smd(n,x,y): o.append(f'(pad "{n}" smd roundrect (at {x:g} {y:g}) (size 0.3 0.7) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.15))')
for i in range(12): smd(f"A{i+1}",-2.75+.5*i,round(C-.66,3))
for i in range(12): smd(f"B{i+1}",2.5-.5*i,round(C+1.04,3))
for x,dy in((4.13,1.25),(4.49,7.20)):
    for s in(-1,1): o.append(f'(pad "SH" thru_hole oval (at {s*x:g} {round(C+dy,3):g}) (size 0.8 {1.37 if dy<2 else 1.4}) (drill oval 0.5 1.1) (layers "*.Cu" "*.Mask" "F.Paste") (remove_unused_layers no))')
o+=[f'(pad "" np_thru_hole circle (at -3.6 {C}) (size 0.65 0.65) (drill 0.65) (layers "F&B.Cu" "*.Mask"))',f'(pad "" np_thru_hole circle (at 3.6 {C}) (size 0.95 0.95) (drill 0.95) (layers "F&B.Cu" "*.Mask"))',
 '(fp_rect (start -4.6 -3.6) (end 4.6 6.85) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))','(fp_line (start -6 5.6) (end 6 5.6) (stroke (width 0.1) (type solid)) (layer "Dwgs.User"))',
 '(fp_text user "PCB edge" (at 0 5.1 0) (layer "Dwgs.User") (effects (font (size 0.6 0.6) (thickness 0.09))))','(fp_rect (start -5.2 -4.0) (end 5.2 7.1) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))']
for s in(-1,1):
    for a,b in((-.55,3.5),): o.append(f'(fp_line (start {s*4.75:g} {a}) (end {s*4.75:g} {b}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
o+=['(fp_circle (center -3.3 -3.55) (end -3.2 -3.55) (stroke (width 0.15) (type solid)) (fill yes) (layer "F.SilkS"))','(fp_text user "${REFERENCE}" (at 0 1 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
 f'(model "${{KIPRJMOD}}/lib/hub_data.3dshapes/{N}.step" (offset (xyz 0 -1.62 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))',')']
open(f"{R}/hw/lib/hub_data.pretty/{N}.kicad_mod","w").write("\n\t".join(o[:-1])+"\n)\n")
