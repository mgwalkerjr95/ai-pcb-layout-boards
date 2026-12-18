from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from pathlib import Path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('VA', 'lib/reportlab/fonts/Vera.ttf'))
pdfmetrics.registerFont(TTFont('VB', 'lib/reportlab/fonts/VeraBd.ttf'))
C=Canvas('../Atlas-Report.pdf',pagesize=(612,792))
C.setTitle('Atlas A0   /   USB-C PD hub   /   Design checks')
C.setAuthor('Atlas hardware project')
navy='#11294B';ink='#1C3450';blue='#1451BA';mute='#495F75';line='#D0DBE8';pale='#EFF5FD';teal='#00665E';red='#A33D14'
def box(x,y,w,h,c):
 C.setFillColor(HexColor(c));C.rect(x,792-y-h,w,h,fill=1,stroke=0)
def txt(x,y,t,sz=10,c=ink,b=0,align=0):
 C.setFillColor(HexColor(c));C.setFont('VB' if b else 'VA',sz*(.835 if b else .891))
 (C.drawRightString if align else C.drawString)(x,792-y,t)
def body(x,y,t,w=528,sz=10.2,lead=14,c=ink):
 a=''
 for wd in t.split():
  if stringWidth((a+' '+wd).strip(),'VA',sz*.891)>w:
   txt(x,y,a,sz,c);a=wd;y+=lead
  else:a=(a+' '+wd).strip()
 txt(x,y,a,sz,c);return y+lead
def title(y,t):txt(42,y,t,15,navy,1)
def init(p,name):
 box(0,0,612,6,blue)
 txt(42,34,'A T L A S     /     A 0',11,blue,1);txt(570,34,'HARDWARE REVIEW    /    18 DEC 2026',9,mute,1,1)
 box(42,46,528,.7,line);txt(42,80,name,25,navy,1)
 box(42,750,528,.7,line);txt(42,769,'ENGINEERING PROTOTYPE     /     VERIFICATION OPEN',8.5,red,1)
 txt(570,769,f'KiCad 10.0.8      /      {p}   of   2',9,mute,0,1)
def row(y,tag,t):
 txt(42,y,tag,10.2,blue,1)
 return body(159,y,t,411,10.1,13.2)
init(1,'USB-C hub with dual 45 W sources')
txt(42,103,'Design target     /     105 W at the ports      •      5 Gb/s and USB 2.0      •      full-size SD',11,teal,1)
box(42,120,528,194,pale)
C.drawImage('../Checks/Atlas.png',41,120 if False else 792-314,266,196,mask='auto',preserveAspectRatio=True)
txt(314,146,'PORT MAP',9.3,blue,1)
for i,(k,t) in enumerate([('J1','24 V DC, 6 A, center positive'),('J2','Computer, data and VBUS sensing'),('J3 / J4','5 V, 1.5 A each, BC1.2 CDP'),('J5 / J6','5 / 9 / 15 V at 3 A each'),('','20 V at 2.25 A each'),('J7','Full-size SD via GL3224-OIY04'),('J8','5-pin SWD, 3.3 V reference')]):
 txt(314,169+i*19,k,10,navy,1);txt(365,169+i*19,t,10.25)
txt(42,330,'KiCad rendering with approximate component bodies. The four mounting holes are 3.2 mm in diameter.',9,mute)
title(359,'How the ports connect')
print(body(42,379,'The HD3SS3220 connects the computer to U5. This USB5744 serves the card reader, the second USB5744 (U6) and both PD ports. U6 serves the two Type-A sockets. The links share a single 5 Gb/s upstream connection. Each PD port has its own HD3SS3212 orientation switch.'))
print(row(436,'Computer VBUS','The netlist shows J2 VBUS connected only to C21, D5 and two sense paths. R11 feeds U4. R12 and R13 feed U5. U4 is strapped as a sink. No local rail or source switch feeds the computer. Measure reverse leakage with each side powered and unpowered.'))
print(row(495,'PD outputs','Each TPS55289 feeds a shunt, a common-source MOSFET pair and a second shunt. Each TCPP02-M18 controls the gates, protects CC, switches VCONN and discharges VBUS. Firmware must control attach, voltage changes and current limits.'))
print(row(550,'Type-A and SD','U6 enables battery charging on ports 1 and 2. U9 and U10 switch and limit each 5 V supply. U8 separately switches the reader supply. Confirm CDP operation during data transfer.'))
title(607,'Simultaneous load estimate')
box(42,621,528,49,pale)
for i,(k,t) in enumerate([('144 W','DC adapter rating'),('105 W','45 + 45 + 7.5 + 7.5 W'),('129.8 W','Estimated input power'),('5.41 A','At 24 V nominal')]):
 x=53+i*131;txt(x,642,k,15,blue,1);txt(x,659,t,8.7,mute)
print(body(42,690,'Assume 90% efficiency for the two PD paths, 21 W from the 5 V rail at 88%, 3.3 W from the 3.3 V rail at 85% and 2 W of input loss. That leaves about 14 W of adapter margin. The 5 V allowance includes the 1.2 V rail, reader and VCONN. Verify losses, droop, inrush and temperature with all four outputs loaded.',528,10.2,14))
C.showPage()
init(2,'Checks and release conditions')
box(42,98,528,46,'#EAF6F3')
for i,(k,t) in enumerate([('0','ERC violations'),('0','DRC violations'),('0','Unconnected pads'),('0','Parity issues')]):
 x=54+i*132;txt(x,118,k,15,teal,1);txt(x,135,t,9.3,teal)
print(body(42,164,'KiCad refilled the copper zones, saved the board and compared it with the schematic. The checks use custom symbols with some passive supply pins. They cannot validate pin functions, power sequencing or part ratings. The Checks folder lists the ignored rules and measured routing data.',528,10,13))
title(221,'Fabrication review')
print(row(242,'Board and drills','The profile centerline measures 100 × 80 mm. Four M3 holes sit 4 mm from both edges. The package includes 11 Gerbers, a job file, 770 plated holes including 24 slots and 13 unplated holes. All unplated holes are round.'))
print(row(294,'Stack and process','Specify JLC04161H-7628, 1.6 mm, ENIG, blue mask, 1 oz outer and 0.5 oz inner copper. Order filled and copper-capped vias for all 687 through vias. Some are in solder pads. Minimum track and clearance are 0.10 mm. Vias start at 0.40 / 0.20 mm.'))
print(row(346,'90 ohm target','The outer-layer traces use 0.246 mm width and 0.154 mm gap over 0.2104 mm prepreg. A 2D odd-mode estimate gives 89.9 ohms for a uniform pair. Escapes use 0.19 or 0.23 mm widths. Ask the fabricator to confirm the final geometry and test a coupon.'))
print(row(399,'Pair measurements','The 35 SuperSpeed sections include nine transmitter launches. Each has matching via counts and at most 0.207 mm P/N track mismatch. This excludes packages and barrels. Review return paths at escapes. USB 2.0 has asymmetric vias, especially J6 with five and eight.'))
title(470,'Open items before release')
for y,k,t in [
(492,'01   Assembly','Check the Amphenol B-row tails against the reduced 0.35 mm finished holes and the 0.65 / 0.77 mm locating holes. Confirm custom IC lands, stencil apertures, placement rotations, connector overhang and the fabricator’s DFM review before ordering.'),
(543,'02   Power','Verify converter stability, effective capacitance at 20 V, hot-plug surge, reset sequencing, fault shutdown, VCONN and discharge. Test every PDO and run both 45 W ports with both 1.5 A loads. Monitor Q1, F1, J1, switchers, inductors, switches and copper.'),
(594,'03   USB and PD','Use a protected fixture first. Check the host for backfeed, both cable orientations, USB 2.0 and 5 Gb/s eyes, BC1.2, SD transfers and all nine LED states. The MCU must configure U6 and run both PD policies. Type-A LEDs indicate a USB link and may miss charge-only loads.')]:
 print(row(y,k,t))
box(42,653,528,77,'#FFF2E9');txt(54,673,'JLCPCB STOCK EXCEPTIONS    /    18 DEC 2026',9.3,red,1)
txt(54,692,'J2, J5, J6     3 × Amphenol 12401548E4#2A     C5189618',10,ink,1)
txt(54,708,'U12, U15     2 × ST TCPP02-M18                         C3662929',10,ink,1)
txt(54,722,'Both showed zero stock. The other 62 BOM lines covered one board at the time of lookup.',9,mute)
C.showPage();C.save()
