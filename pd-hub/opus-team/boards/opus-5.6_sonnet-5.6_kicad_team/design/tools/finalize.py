"""python3: finalize.py built.kicad_pcb hw/usbpd_hub.kicad_pcb -> adds the JLC04161H-7628 stackup and title block to the saved board text."""
import sys,re
s=open(sys.argv[1]).read()
def cu(n): return f'(layer "{n}" (type "copper") (thickness {0.035 if n[0] in "FB" else 0.0152}))'
def di(k,t,th,m,er): return f'(layer "dielectric {k}" (type "{t}") (thickness {th}) (material "{m}") (epsilon_r {er}) (loss_tangent 0.02))'
st='(stackup (layer "F.SilkS" (type "Top Silk Screen") (color "White")) (layer "F.Paste" (type "Top Solder Paste")) (layer "F.Mask" (type "Top Solder Mask") (color "Green") (thickness 0.0152) (epsilon_r 3.8)) '+" ".join([cu("F.Cu"),di(1,"prepreg",0.2104,"7628",4.4),cu("In1.Cu"),di(2,"core",1.065,"FR4",4.6),cu("In2.Cu"),di(3,"prepreg",0.2104,"7628",4.4),cu("B.Cu")])+' (layer "B.Mask" (type "Bottom Solder Mask") (color "Green") (thickness 0.0152) (epsilon_r 3.8)) (layer "B.Paste" (type "Bottom Solder Paste")) (layer "B.SilkS" (type "Bottom Silk Screen") (color "White")) (copper_finish "ENIG") (dielectric_constraints no))'
if "(stackup" not in s: s=s.replace("(setup","(setup\n\t\t"+st,1)
if "(title_block" not in s: s=re.sub(r'(\n\t\(paper "[^"]*"[^\n]*\))',r'\1\n\t(title_block (title "USB-C PD hub") (date "2026-12-23") (rev "A") (comment 1 "100 x 80 mm, 4 layers, JLC04161H-7628, 90 ohm pairs 0.20/0.127 mm on L1 over L2"))',s,count=1)
s=re.sub(r'"unconnected-\([^"]*"',lambda m:m[0].replace("/","{slash}"),s)
open(sys.argv[2],"w").write(s)
