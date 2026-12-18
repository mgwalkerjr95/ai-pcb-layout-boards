from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
import reportlab,reportlab.pdfbase.pdfmetrics as fonts, os
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
for name,font in [('Vera','Vera.ttf'),('VeraBold','VeraBd.ttf')]:
 fonts.registerFont(TTFont(name,os.path.join(os.path.dirname(reportlab.__file__),'fonts',font)))
W,H=660,900
c=Canvas('output/Checks.pdf',pagesize=(W,H))
c.setTitle('USB-C PD hub   /   R0 design checks')
navy='#132F46';teal='#006F65';grey='#536C7C';orange='#AC421A';white='#FFFFFF'
def txt(x,y,t,size=11,col=navy,b=False):
 c.setFillColor(HexColor(col));c.setFont('VeraBold' if b else 'Vera',size);c.drawString(x,H-y,t)
def rect(x,y,w,h,color):
 c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def head(no,title):
 global y
 rect(0,0,W,7,teal);txt(35,37,'USB-C PD HUB    /    R0      •      17 DEC 2026',10,teal,True);txt(478,37,'ENGINEERING REVIEW',10,orange,True)
 txt(35,78,title,26,navy,True)
 rect(35,850,590,1,'#C6D5DE');txt(35,874,'DO NOT FABRICATE OR POWER    /    Unqualified electrical design',10,orange,True);txt(585,874,f'{no}  /  2',10,grey)
 y=98
def section(t,color=teal):
 global y
 txt(35,y+16,t,14,color,True);y+=25
def para(t):
 global y
 p=Paragraph(t,ParagraphStyle('text',fontName='Vera',fontSize=11.8,leading=17.2,textColor=HexColor(navy)))
 _,h=p.wrap(590,890);p.drawOn(c,35,H-y-h);y+=h+9
def link(t,a):
 return '<a color="#006F65" href="'+a+'"><u>'+t+'</u></a>'
def end():
 print('Last line',y);assert y<860;c.showPage()
def ti(s):return link(s.upper(),'https://www.ti.com/lit/ds/symlink/'+s+'.pdf')
head(1,'Design checks and release blockers')
rect(35,98,590,55,'#FDF0E8')
txt(46,119,'HOLD     /     90 Ω routing and simultaneous full-load operation remain unresolved.',11,orange,True)
txt(46,140,'The Gerbers and drills are for CAM inspection only. No prototype was built or tested.',11,navy)
y=166
section('Connectivity and mechanics')
para('The 100 × 80 mm layout has four 3.2 mm mounting holes on a 92 × 72 mm pattern. The jack and host face the top edge, both pairs of outputs face the bottom edge, and the SD socket faces left. The board origin is at the centre. All components are on top.')
para('tscircuit source, netlist, schematic placement, PCB placement, PCB style and Gerber-based shorts checks passed. The pin map matched all 1,276 pad locations and net assignments. A separate polygon contact check found zero opens and shorts on 249 nets, including all pours. This checks agreement with the design data. Incorrect pin definitions can still pass.')
para('The pin check gave 127 warnings about missing pin attributes. All 310 footprints lack formal courtyards. Check body and cable clearances, land patterns, pin numbering and paste coverage against vendor drawings. Some vendor pads were rectangularized, including adjusted corner pads on U13.')
section('SuperSpeed routing',orange)
para('Fourteen paired runs on L4 use 0.190 mm traces with a nominal 0.130 mm gap. The 35 measured segments include AC coupling, orientation switching and ESD branches. Individual escapes vary in width, spacing, layer and via count. A2TX has the largest difference in summed planar copper length at 4.667 mm. These sums include branches and exclude via barrels. They are not propagation delays.')
para('The '+link('starting geometry','https://www.indierf.com/notes/usb-90-ohm-differential-pair-width')+' assumes a different dielectric thickness from the '+link('JLC04161H-7628 example','https://jlcpcb.com/features/4-layer-pcb')+'. L2 ground and split L3 supply copper both carry some signals. Return paths are interrupted. Reroute the breakouts and transitions against continuous references, solve the final stackup, tune skew and verify the channels by TDR and USB eye tests. USB 2.0 timing also needs validation.')
section('Power distribution',orange)
para('The external loads total 105 W from a 144 W input. At an assumed 90% conversion efficiency the outputs alone draw 116.7 W or 4.86 A at 24 V. The remaining 27.3 W must cover hubs, SD, MCU, VCONN and other losses. This is a budget estimate.')
para('An erosion test of merged copper found paths passing 0.10 mm and failing 0.15 mm between Q1 and U21, U21 and R37, U27 and R73, and J6 pin A4 and U25. The test treats vias as ideal and ignores parallel current sharing. Rework supply and return paths, shunt sensing, switch loops and thermal copper. Verify drop, ripple, transient response, current limits and temperature at simultaneous full load.')
end()
head(2,'Circuit decisions and fabrication checks')
section('Computer port and downstream topology')
para('J2 is a UFP. HOST_VBUS touches only its four VBUS pins, R11 into the U1 detection divider, R26 into the '+ti('hd3ss3220')+' detector, and D3 to ground. There is no intentional path from a local supply to J2 VBUS. Measure leakage and backfeed with either supply absent, hot plugging and faults before attaching a computer. No galvanic isolation is provided.')
para('The two '+link('USB5744','https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/USB5744-Data-Sheet-DS00001855.pdf')+' hubs use port 1 for the cascade and '+link('GL3224-OIY04','https://datasheet.lcsc.com/lcsc/1808301211_Genesys-Logic-GL3224-OIY04_C157357.pdf')+' respectively. Ports 3 and 4 serve the Type-C outputs on U1 and Type-A outputs on U2. Port 2 is strapped off on both hubs. The links share upstream bandwidth. Verify strap decoding, reader variant, SD supply sequencing, card detection and write protection.')
section('Power and firmware assumptions')
para('Use a regulated 24 V centre-positive supply with a matching 6 A or higher plug for the '+link('PJ-063AH','https://www.sameskydevices.com/product/resource/pj-063ah.pdf')+'. F1, Q1 and D2 provide input protection. Check reverse polarity, fuse coordination, inrush and worst-case TVS clamping against all device limits. Two '+ti('lmr51450')+' stages generate 5 V and 3.3 V. V12 denotes 1.2 V.')
para('The '+link('STM32G0B1','https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf')+' must supervise both UCPD ports. Each targets 5, 9 and 15 V at 3 A and 20 V at 2.25 A. Use '+ti('tps55289')+' internal feedback at addresses 0x74 and 0x75, '+ti('tps25947')+' switching, '+ti('hd3ss3212')+' orientation, '+ti('tpd6s300')+' protection and '+ti('tps2553')+' VCONN only on the unused CC contact. Validate loop stability and interlocks. Check the 330 Ω discharge resistor for a 1.21 W initial pulse at 20 V and verify safe discharge timing.')
para('Both '+ti('tps2546')+' switches are strapped for CDP. USB-A LEDs infer attachment from load status and '+ti('ina190')+' current readings and may miss low-load devices. All nine LEDs are MCU-controlled. Host and PD attach use CC state. The two contract LEDs require successful negotiation. Firmware, hub reset sequencing and protocol tests are outside this package.')
section('Fabrication and sourcing')
para('The 1.6 mm, four-layer data contain 1,831 routed paths, 338 pours and 635 through vias with 0.40 mm lands and 0.20 mm drills. The geometry screen used 0.10 mm track and copper gap, 0.20 mm drill to unrelated copper and 0.25 mm hole edge spacing. Of 130 via lands touching pads, 91 drills intersect pads. Specify filled and copper-capped vias and obtain a '+link('fabricator DFM review','https://jlcpcb.com/capabilities/pcb-capabilities')+' for the actual stackup.')
para('The export contains 678 plated drill operations including 16 slots, plus seven non-plated holes. USB-C shell paste flashes were omitted. Verify stencil windows before assembly. Supplier data showed 303 of 310 placements available for one board. L3, R41, R60, C143 and C147 showed zero stock. R5 and R26 still need exact selections. The BOM links to part pages. Stock can change.')
end();c.save()
