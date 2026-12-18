from copper import *
load('work/full/wires.json')
ob=list(objects())
for ref in ('U21-7 U22-7 U21-11 U22-11 R37-1 R37-2 R56-1 R56-2 U24-5 U24-6 U25-5 U25-6 R73-1 R73-2 R69-2 Q1-3 U27-1 U26-1 D4-2 D5-2 J5-8 J5-13 J6-8 J6-13 C115-1 C116-1 C138-1 C139-1 L2-2 L3-2 L1-2').split():
 p=pads[ref];x,y=p['x'],p['y'];g=Point(x,y);n=p['net']
 z=sorted([(round(g.distance(q),3),k) for k,nn,ll,q in ob if n!=nn or k.startswith('v')])
 if ref in 'Q1-3 L2-2 L1-2 R37-1 R56-1 R56-2 C138-1 C139-1 D4-2 D5-2 R69-2'.split():continue
 a=[]
 for yy in range(-8,9):
  if abs(yy*.2)>p['h']/2+.04:continue
  for xx in ([0] if p['w']<1 else [-.4,0,.4]):
   g=Point(x+xx,y+yy*.2);d=min(g.distance(h) for k,nn,ll,h in ob if n!=nn or k.startswith('v'))
   if d>.303:a.append((round(x+xx,3),round(y+yy*.2,3)))
 print(ref,a)
