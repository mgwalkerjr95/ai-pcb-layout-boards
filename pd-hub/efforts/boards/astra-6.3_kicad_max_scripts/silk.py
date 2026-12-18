graphics=[]
def marking(line,r=.15,b=0):
 for (x,y),(X,Y) in zip(line,line[1:]):
  graphics.append(f'(gr_line (start {at(x,y)})(end {at(X,Y)})(stroke(width {r})(type default))(layer "{"B" if b else "F"}.SilkS"))')
def spot(x,y,b=0,d=.35):
 graphics.append(f'(gr_circle (center {at(x,y)})(end {at(x+d/2,y)})(stroke(width .10)(type default))(fill yes)(layer "{"B" if b else "F"}.SilkS"))')
def frame(x,y,w,h,b=0):
 marking([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2),(x-w/2,y-h/2)],.16,b)
# Nameplate
txt('QUAY',81.6,47.1,2.65)
txt('5 Gb/s    /    105 W    /    REV A',80.8,51,.88)
for x,X in [(69,74.2),(88.9,94.1)]:
 for i in range(3):marking([(x,46+i*.95),(X-1.1,46+i*.95),(X-.6,45.5+i*.95),(X,45.5+i*.95)],.25)
marking([(69,49.47),(94.1,49.47)],.12)
txt('PC',35,2.4,1.55);txt('DATA ONLY',35,4.72,.82)
txt('PWR',57.9,5,.87);txt('FAULT',57.35,8,.83)
txt('24 V   6 A',85.4,1.7,1.20);txt('CENTER +',85.4,3.8,.91)
marking([(80.25,5.05),(85.88,5.05)],.17)
txt('F1   8 A',82.4,7.75,.8)
txt('SD',5.1,40.5,1.4)
marking([(3.1,40.5),(1.05,40.5),(1.8,39.75)],.2);marking([(1.05,40.5),(1.8,41.25)],.2)
for i,x in enumerate([17,38]):
 txt('A'+str(i+1),x,57.1,1.49);txt('5 V   1.5 A   CDP',x,59.45,.85)
 marking([(x-4.95,60.67),(x+4.95,60.67)],.14)
 txt('LINK',x-9.4,65.65,.76)
 txt('+',x-6.78,60.40,.89)
for i,x in enumerate([61,84]):
 txt('C'+str(i+1),x-1.4,66.2,1.5)
 txt('45 W',x-1.4,68.6,.94)
 marking([(x-4.6,70.03),(x-3.35,70.03)],.17)
 txt('LINK',x-7.1,76.7,.74)
 txt('PD',x+7.1,79.10,.73)
for x in [57.7,95.1]:txt('+',x-3.08,17.9,1.04)
for i,v in enumerate(['3V3','IO','GND','CLK','RST']):txt(v,47.2,62.92+i*2.54,.81)
txt('SWD',49.7,76.6,1.01)
frame(50.75,68,2.69,12.8)
marking([(49.45,64.19),(52.05,64.19)],.14)
# Cathodes and pin 1
for label,n,x,y in leds:marking([(x-.52,y+1.53),(x+.52,y+1.53)],.17)
for x,y,X,Y,b in [(65-1.22,9.47,65+1.22,9.47,0),(91.35,15.8,91.35,16.44,0),(70,71.35,70,72.65,0),(89.,71.35,89.,72.65,0),(51.36,8.02,51.36,8.72,0),(13.49,64.4,13.49,65.6,1),(34.49,64.4,34.49,65.6,1)]:marking([(x,y),(X,Y)],.18,b)
for x,y in [(44.45,29.37),(56.47,43.52),(45.65,16.47),(52.02,11.92),(37.25,34.25),(32.24,21.72),(63.98,61.7),(86.98,61.7),(5.8,44.63),(32.63,10.86),(19.26,2.92),(67.94,31.3),(86.94,31.3),(45.77,51.55)]:spot(x,y)
for x,y in [(27.3,52.75),(69.65,59.35),(97.12,51.82)]:spot(x,y,1)
txt('L1    SIGNAL',10,49,1.0,0,1)
txt('L2    GROUND',10,51,1.0,0,1)
txt('L3    GND / PWR',10,53,1.0,0,1)
txt('L4    SIGNAL',10,55,1.0,0,1)
txt('JLC04161H-7628',10,58.7,.85,0,1)
