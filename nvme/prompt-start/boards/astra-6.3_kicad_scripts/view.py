from inspectlib import *
from PIL import Image,ImageDraw
f=s.loads(open('../Kestrel.kicad_pcb').read())
for lay in ['In2.Cu','In1.Cu','B.Cu','F.Cu']:
 img=Image.new('RGB',(1400,1120),'#142330')
 w=ImageDraw.Draw(img)
 def conv(x,y,*a):return round((x-90)*40),round((y-85)*40)
 colors={'+5V_SW':'#7e638b','+3V3':'#ca7653','GND':'#799898','+1V0':'#a0a73c','VBUS':'#af4459'}
 for z in many(f,'zone'):
  if one(z,'layer')[1]!=lay:continue
  for p in many(z,'filled_polygon'):
   xy=[conv(*t[1:]) for t in many(one(p,'pts'),'xy')]
   w.polygon(xy,colors[one(z,'net')[1]])
 for t in many(f,'segment'):
  if one(t,'layer')[1]!=lay:continue
  w.line((conv(*one(t,'start')[1:]),conv(*one(t,'end')[1:])),colors.get(one(t,'net')[1],'#ebcda4'),round(one(t,'width')[1]*40))
 for t in many(f,'via'):
  x,y=conv(*one(t,'at')[1:]);w.ellipse([x-9,y-9,x+9,y+9],colors.get(one(t,'net')[1],'#e9c230'));w.ellipse([x-4,y-4,x+4,y+4],'#182535')
 img.resize((980,784)).save(lay+'.png')
