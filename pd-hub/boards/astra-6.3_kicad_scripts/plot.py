from design import *
from PIL import Image,ImageDraw,ImageFont
import sys
S=int(sys.argv[1]);z=int(sys.argv[2]);im=Image.new('RGB',(100*S,80*S),'#142a34');p=ImageDraw.Draw(im)
for x in range(0,100,5):
 for y in range(0,80,5):
  p.text((x*S,y*S),f'{x},{y}',fill='#497079')
for k in parts:
 for i,x,y,w,h,j,m,o,t in k.pins():
  if k.z!=z and not j:continue
  p.rectangle(((x-w/2)*S,(y-h/2)*S,(x+w/2)*S,(y+h/2)*S),fill='#dbba7e' if t.endswith('_P') else '#e57048' if t.endswith('_N') else '#445560' if t=='GND' else '#33888b')
 if k.z==z and k.r[0] in 'JULQ':p.text((k.x*S,k.y*S),k.r,anchor='mm')
if os.path.exists('routes'):
 for l in open('routes'):
  t,*q=l.split();x,y,u,v,a,w=map(float,q)
  if a==z:p.line((x*S,y*S,u*S,v*S),fill=('#e6a836' if t.endswith('_P') else '#fc673b' if t.endswith('_N') else '#7a87a7' if t=='GND' else '#5dd79d'),width=max(1,round(S*w)))
  elif a==4:p.ellipse(((x-.2)*S,(y-.2)*S,(x+.2)*S,(y+.2)*S),outline='#b0b3be')
if len(sys.argv)>3:im=im.crop([int(i)*S for i in sys.argv[3:]])
im.save('lay.png')
