from design import *
from shapely.geometry import box as bbox, Point,LineString
from shapely.strtree import STRtree
def geom(p):
 a=p['W']/2;h=p['H']/2;x,y=p['X'],p['Y']
 if p['s']=='circle':return Point(x,y).buffer(a)
 if p['s']=='oval':return bbox(x-a+min(a,h),y-h+min(a,h),x+a-min(a,h),y+h-min(a,h)).buffer(min(a,h))
 return bbox(x-a,y-h,x+a,y+h)
for b in range(2):
 objs=[]
 for a in parts.values():
  for p in a['pads']:
   if b==p['b'] or p['d']:objs.append((geom(p),p['n'],p['ref']+'.'+p['num']))
 for n,l,w,x,y,X,Y in tracks:
  if l==b:objs.append((LineString([(x,y),(X,Y)]).buffer(w/2),n,f'{n}@{x:.2f},{y:.2f}'))
 for n,x,y,w,d in vias:objs.append((Point(x,y).buffer(w/2),n,f'v{n}@{x:.2f},{y:.2f}'))
 tree=STRtree([a[0] for a in objs])
 for i,(a,n,k) in enumerate(objs):
  for j in tree.query(a.buffer(.101)):
   if j>=i:continue
   c,m,l=objs[j]
   if (m!=n or '.' in k and '.' in l and '@' not in k+l and k.split('.')[0]!=l.split('.')[0]) and a.distance(c)<.099999:
    print(b,k,l,round(a.distance(c),4))
 if 'plot' in sys.argv:
  from PIL import Image,ImageDraw,ImageFont
  s=16;im=Image.new('RGB',(100*s,80*s),'#18212a');d=ImageDraw.Draw(im)
  for z in parts.values():
   if z['b']!=b or not z['body']:continue
   x,y=z['x'],z['y'];w,h=z['body'][::(-1 if z['r']%180 else 1)]
   d.rectangle(((x-w/2)*s,(y-h/2)*s,(x+w/2)*s,(y+h/2)*s),'#33414c','#668599')
  for a,n,k in objs:
   color={G:'#56737d',V:'#fdc765',K:'#ea8e3a',M:'#eb4d46',B:'#db8188'}.get(n,'#6ae9be' if n.endswith(('_P','_N')) else '#ad95bf')
   d.polygon([(x*s,y*s) for x,y in a.exterior.coords],color)
  for z in parts.values():
   if z['b']!=b:continue
   x,y=z['x'],z['y'];d.text((x*s,y*s),z['ref'],fill='#ffffff',anchor='mm',stroke_width=1,stroke_fill='#1a2631')
  for x in range(0,100,5):
   for y in range(0,80,5):
    d.text((x*s+1,y*s),str(x if not y else y if not x else '.'),fill='#aaa')
  im.save('work/l'+str(b)+'.png')
