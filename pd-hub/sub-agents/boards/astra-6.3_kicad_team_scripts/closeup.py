from finish import *
from PIL import Image,ImageDraw
load(['usb','mcu','rails','pd','hubs'])
vs,ss=json.load(open('paths.json'))
n=sys.argv[1]
x0,y0,z,kx,ky=map(float,sys.argv[2:])
scale=115
im=Image.new('RGB',(int(kx*scale),int(ky*scale)),'#171c2b');d=ImageDraw.Draw(im)
def loc(x,y):return round((x-x0)*scale),round((y-y0)*scale)
def color(k):return '#ffbb11' if k==n+'_P' else '#55ddee' if k==n+'_N' else '#545c73'
for b in pads:
 if b.z in [z,2]:
    d.polygon([loc(x,y) for x,y in padgeom(b).exterior.coords],color(b.net))
for m,x,y,u,v,l,w in ss:
 if z==l:
    d.polygon([loc(x,y) for x,y in sh.LineString([(x,y),(u,v)]).buffer(w/2).exterior.coords],color(m))
for m,x,y in vs:
 d.ellipse([loc(x-.225,y-.225),loc(x+.225,y+.225)],color(m));d.ellipse([loc(x-.1,y-.1),loc(x+.1,y+.1)],'#171c2b')
for x in np.arange(x0,x0+kx,.5):
 for y in np.arange(y0,y0+ky,.5):d.point(loc(x,y),'white')
 d.text(loc(x,y0),str(x),'white')
for y in np.arange(y0,y0+ky,.5):d.text(loc(x0,y),str(y),'white')
im.save('close.png')
