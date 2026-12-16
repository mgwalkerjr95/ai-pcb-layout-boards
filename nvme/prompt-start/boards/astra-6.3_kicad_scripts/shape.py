from pathlib import Path
import math
silver=(.67,.69,.71)
dark=(.07,.08,.09)
body=(.14,.145,.15)
gold=(.9,.66,.19)
def save(name):
 Path('../Models/'+name+'.wrl').write_text('#VRML V2.0 utf8\n# Kestrel A1  |  approximate fit envelope, dimensions in mm\nTransform { scale 0.3937007874 0.3937007874 0.3937007874 children [\n'+''.join(items)+']}\n')
 items.clear()
items=[]
def box(x,y,z,w,h,d,c):
 items.append(f'Transform {{ translation {x} {y} {z} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {c[0]} {c[1]} {c[2]} specularColor .18 .18 .18 shininess .36 }} }} geometry Box {{ size {w} {h} {d} }} }} ] }}\n')
box(0,0,.43,7.96,7.96,.75,dark)
box(0,0,.04,4.46,4.46,.08,silver)
for i in range(16):
 for s in [-1,1]:
  box(i*.4-3,s*3.8,.095,.2,.4,.19,silver);box(s*3.8,i*.4-3,.095,.4,.2,.19,silver)
box(-3.25,3.25,.812,.4,.4,.025,body)
save('JMS583')
box(0,0,.58,21.9,7.7,1.06,dark)
box(0,1.98,2.36,21.9,3.8,2.44,dark)
box(0,-1.89,1.78,21.9,3.94,1.34,body)
box(0,-1.89,3.8,21.9,3.94,.76,dark)
for x in [-10.45,10.45,6.125]:box(x,-1.88,2.91,.89,4,.93,dark)
for i in range(1,76):
 if 59<=i<=66:continue
 x=-9.25+(i-1)*.25;s=1 if i%2 else -1
 box(x,3.92*s,.14,.18,.9,.24,silver)
 box(x,-2.3,3.34 if i%2 else 2.51,.17,2.8,.1,gold)
for s in [-1,1]:
 box(s*10.32,3.53,.24,1,1.35,.37,silver)
 box(s*10,-1.5,-.32,.78 if s<0 else 1.4,.78 if s<0 else 1.4,.66,dark)
save('KeyM')
box(0,1.06,1.62,8.5,5.65,.63,dark)
box(0,-2.54,1.53,8.8,2.5,2.9,body)
for s in [-1,1]:
 box(0,.27,1.63+1.5*s,8.56,8.47,.22,silver)
 box(4.47*s,.27,1.63,.24,8.47,2.91,silver)
 for y in [2.555,-2.805]:box(4.32*s,y,.05,.3,1.42,2.4,silver)
 for i in range(12):
  box(-2.75+i*.5,1.96,1.62+.33*s,.23,3.12,.05,gold)
  box(-2.75+i*.5,2.57+s*.65,.11,.24,.63,.22,silver)
save('TypeC')
