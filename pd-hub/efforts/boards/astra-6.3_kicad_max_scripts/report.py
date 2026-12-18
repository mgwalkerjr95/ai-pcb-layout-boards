import sys;sys.path.insert(0,'work/lib')
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for name,fn in [('Sans','Vera'),('Bold','VeraBd')]:pdfmetrics.registerFont(TTFont(name,'work/lib/reportlab/fonts/'+fn+'.ttf'))
W,H=A4;c=canvas.Canvas('Report.pdf',pagesize=A4)
c.setTitle('Quay Rev A | USB-C PD hub | Design checks');c.setAuthor('Quay hardware')
ink='#102b39';teal='#036f70';lt='#c8d7d9';pale='#eaf5f3';grey='#415767';gold='#98451b'
def text(x,y,t,sz=9.6,b=False,color=ink):
 c.setFillColor(HexColor(color));f='Bold' if b else 'Sans';c.setFont(f,sz);c.drawString(x,H-y,t)
 if x+pdfmetrics.stringWidth(t,f,sz)>W-25:print('OVER',x+pdfmetrics.stringWidth(t,f,sz),t)
def rule(y,x=34,X=561,col=lt,w=.7):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,H-y,X,H-y)
def rect(x,y,w,h,col):
 c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def lines(x,y,t,sz=9.4,lead=14,color=ink,b=False):
 for j,v in enumerate(t.split('|')):text(x,y+lead*j,v,sz,b,color)
def section(y,n,t):
 text(34,y,n,10,True,teal);text(64,y,t,12.3,True)
rect(0,0,W,9,teal)
text(34,36,'QUAY    /    HARDWARE REVIEW',9,True,teal);text(412,36,'REV A     •     18 DEC 2026',9,True,grey)
text(33,72,'USB-C PD hub',27,True)
text(35,93,'Engineering prototype    /    100 × 80 mm    /    Four layers    /    5 Gb/s + USB 2.0',10,False,grey)
c.drawImage('build/Bare-board.png',32,H-281,205,166,mask='auto',preserveAspectRatio=True)
text(253,131,'105 W across four outputs',15,True,teal)
lines(254,153,'Each USB-C output offers 5, 9 and 15 V at 3 A,|plus 20 V at 2.25 A. Each Type-A CDP supplies|5 V at 1.5 A. Both hubs share one upstream link.',9.3)
lines(254,211,'The 24 V, 6 A input provides 144 W. A full-load|budget including conversion and distribution losses|estimates 134 W or 5.6 A. Verify continuous power|and temperature on hardware.',9.3)
rule(297)
section(321,'01','Electrical and layout checks')
for i,(h,t) in enumerate([
 ('KiCad 10.0.8','ERC and DRC returned zero errors or warnings. The parity check found no|mismatches. All 231 connected nets match the exported schematic.'),
 ('Computer port','J2 is a fixed UFP. Its VBUS only feeds detection, discharge and protection.|No board supply connects to PCVB. Check leakage with either side off.'),
 ('SuperSpeed','All seven links use paired outer-layer routing. The longest path is 52.57 mm.|Worst P/N copper mismatch is 0.107 mm over 20 paths including plug flips.'),
 ('90 Ω target','0.245 mm width and 0.155 mm gap give 89.7 Ω in a uniform-section model.|Confirm the actual stack, etch and impedance coupon with the fabricator.'),
 ('Power routing','At 4 A the copper model estimates 43 mV from L1 to the Type-A switch.|Calibrate PD droop compensation and trip points at the receptacles.'),
 ('Fabrication','The Gerber profile closes at 100 × 80 mm. All 915 plated hits, including 24|slots, and seven unplated holes match CAD. Four Ø3.2 mm holes fit M3.')]):
 y=347+41*i;text(34,y,h,9.1,True,teal);lines(147,y,t,9.15,13.2)
 if i<5:rule(y+24,147)
rule(586)
section(611,'02','Build conditions')
lines(34,635,'Order JLC04161H-7628, ENIG and resin-filled, copper-capped vias. Use a regulated, center-positive|supply and a rated mating plug. Firmware is excluded and required for hub startup, PD and indicators.',9.25)
lines(34,674,'The 314 placements use 72 order codes. J1, U12 and U15/U16 showed zero local stock. J3/J4 had|limited availability. See Stock-exceptions.csv and confirm allocation and assembly rotations.',9.25)
rect(34,711,527,79,'#fcf2e8')
text(46,731,'HARDWARE VALIDATION PENDING',8.8,True,gold)
lines(46,750,'Test backfeed, faults, turn-on and discharge before connecting a computer. Check PD and CDP,|USB eyes, SD operation, ESD and all four loads together at temperature. The files contain CAD|checks and design estimates. No prototype was assembled or tested.',9.05,13.2)
text(34,815,'Details and references in Engineering.md',8.4,False,grey);text(484,815,'QUAY   /   01',8.4,True,teal)
c.save()
