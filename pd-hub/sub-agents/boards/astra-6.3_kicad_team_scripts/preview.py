import json
from PIL import Image,ImageDraw
vs,ss=json.load(open('paths.json'))
im=Image.new('RGB',(1200,960),'#091322');d=ImageDraw.Draw(im)
for l in open('pads.txt'):
 ref,n,x,y,w,h,z,*_=l.split()
 x,y,w,h=[float(t)*12 for t in (x,y,w,h)]
 d.rectangle((x-w/2,y-h/2,x+w/2,y+h/2),fill='#455063' if z=='0' else '#394456')
for n,x,y,u,v,z,w in ss:
 if n.endswith(('_P','_N','_DP','_DM')):
    color=['#409e87','#f76351'][z]
 elif n in ['VIN','+5V','+1V2','+3V3']:color={'VIN':'#ffae20','+5V':'#ff72bd','+1V2':'#4ba0df','+3V3':'#998baa'}[n]
 else:continue
 d.line((x*12,y*12,u*12,v*12),color,int(w*12)+1)
for n,x,y in vs:
 if n in ['VIN','+5V','+1V2','+3V3']:
    d.ellipse((x*12-2.6,y*12-2.6,x*12+2.6,y*12+2.6),'white')
im.save('preview.png')
