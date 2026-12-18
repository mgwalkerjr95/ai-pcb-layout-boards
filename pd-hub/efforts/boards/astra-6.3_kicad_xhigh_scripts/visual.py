from book import *
# Scaled mechanical envelopes for the project viewer. Native VRML units are 0.1".
models=out/'Bodies.3dshapes';models.mkdir(exist_ok=True)
metal='.68 .72 .76';m2='.42 .47 .5';pin='.77 .63 .34';dark='.075 .085 .1';ink='.87 .89 .9';gray='.22 .25 .27';blue='.07 .28 .7'
def material(c):return 'appearance Appearance { material Material { diffuseColor '+c+' specularColor .18 .18 .18 shininess .32 } }'
def model(o):return o.fp+('_'+o.v if o.fp=='LED_0603' else '')
def mesh(o):
 ss=['#VRML V2.0 utf8\n# Atlas nominal package envelope only\nTransform { children [']
 def add(x,y,z,c,g,rt=''):
  ss.append(f'Transform {{ translation {x/2.54:.4f} {-y/2.54:.4f} {z/2.54:.4f} {rt} children [ Shape {{ {material(c)} geometry {g} }} ] }}')
 def block(x,y,z,w,h,H,c):add(x,y,z+H/2,c,f'Box {{ size {w/2.54} {h/2.54} {H/2.54} }}')
 def cyl(x,y,z,r,h,c,hor=False):
  count=32;coords=[];faces=[]
  for side in [-1,1]:
   for i in range(count):
    a=2*pi*i/count;u=cos(a)*r;v=sin(a)*r;t=h*side/2
    vec=(u,-t,v) if hor else (u,v,t)
    coords.append(' '.join(f'{d/2.54:.6f}' for d in vec))
  for i in range(count):
   j=(i+1)%count;faces.append([i,j,j+count,i+count])
  faces.append(list(reversed(range(count))));faces.append(list(range(count,count*2)))
  geo='IndexedFaceSet { solid FALSE coord Coordinate { point [ '+', '.join(coords)+' ] } coordIndex [ '+', '.join(' '.join(map(str,ls))+' -1' for ls in faces)+' ] }'
  add(x,y,z if hor else z+h/2,c,geo)
 fp=o.fp;r=o.r[0];w,h,*dx=o.body
 if r=='H':return
 for i,x,y,s,t,d in o.geom:
  if not i:continue
  if d:
   block(x,y,-2,.45,.44,2.45,m2)
  elif s*t<=3 or r in 'RLCDY':
   block(x,y,.01,s*.78,t*.78,.16,metal)
 if fp=='Amphenol_USB_C_24':
  block(0,-1.1,.23,8.86,7.6,3.18,metal)
  block(0,2.68,.12,8.94,5.1,.22,metal);block(0,2.68,3.26,8.94,5.1,.22,metal)
  for a in (-1,1):block(a*4.35,2.68,.3,.25,5,3,metal)
  block(0,3.5,1.55,6.7,2.88,.48,dark)
  for i in range(12):block(-2.75+.5*i,4,2.02,.21,1.76,.035,pin)
  for a in (-1,1):block(3.2*a,-2.65,3.4,.44,2,.08,m2)
 elif fp=='USB3_Molex_A':
  block(0,.5,.43,13.35,5,5.64,blue)
  for x in (-6.65,6.65):block(x,4.65,.32,.38,14.2,5.94,metal)
  for z in [.18,6.08]:block(0,4.65,z,13.67,14.2,.32,metal)
  block(0,6.4,3.8,11.5,10.1,1.75,blue)
  for a in (-1,1):block(a*3.15,7.95,6.4,1.5,4.4,.02,m2)
 elif fp=='CUI_PJ063AH':
  block(0,5.4,0,9.8,12.8,10.65,dark);cyl(0,11.85,5.35,3.68,.35,gray,True);cyl(0,12.1,5.35,2.95,.22,dark,True);cyl(0,12.26,5.35,1,.3,metal,True)
 elif fp=='SD_Hirose':
  block(0,0,.12,27.8,30.4,.5,dark);block(0,-11.4,.5,27.9,6.6,2.2,dark)
  for s in [-1,1]:block(13.35*s,0,.4,1.28,30.35,2.5,dark)
  block(0,.98,2.74,27.95,28.25,.26,metal)
  for x in (-9,-3,3,9):block(x,-7,3,1.45,5,.012,m2)
  for x in (-12.4,12.4):block(x,5,3,.58,12,.02,m2)
 elif fp=='SWD_1x05':
  block(0,0,.05,12.68,2.5,2.4,dark)
  for a in range(-2,3):block(2.54*a,0,-2.8,.62,.62,11.2,pin)
 elif r=='U' or fp=='SO8':
  W,H,z={'LQFP48':(7,7,1.4),'QFN32':(5,5,.8),'QFN18':(3.5,3.5,.55),'SO8':(3.98,4.94,1.5),'DRR12':(3,3,.79),'RKS20':(2.5,4.5,.8),'RNH30':(2.5,4.5,.75),'RYQ21':(5,3,.9),'VQFN56':(7,7,.86)}.get(fp,(1.64,2.91,1.05))
  block(0,0,.13,W,H,z,dark)
  i,x,y,*_=o.geom[0];cyl(min(W/2-.35,max(.34-W/2,x)),min(H/2-.36,max(.36-H/2,y)),.13+z,.142,.014,gray)
 elif fp=='TO252':
  block(1,0,.23,6.4,6.45,2.23,dark);block(5,0,.08,2,5.15,.5,metal)
 elif fp=='Al_6x6':
  block(0,0,.1,6.42,6.42,.65,dark);cyl(0,0,.74,3.15,5.2,metal);block(2.2,0,5.94,.95,3.4,.025,gray)
 elif r=='L':
  block(0,0,.1,w-.35,h-.12,6.7 if fp=='L_L7' else 2.86,gray)
 elif r=='Y':block(0,0,.15,3.2,2.5,.72,m2);block(0,0,.87,2.97,2.28,.08,metal)
 elif fp=='LED_0603':
  block(0,0,.14,1.6,.8,.24,ink);block(0,0,.38,1.18,.8,.36,{'RD':'.87 .14 .12','GN':'.13 .68 .43','BL':'.18 .5 .94'}[o.v])
 elif fp in ['D_SMB','D_SMA']:
  block(0,0,.15,4.45,h-.1,2.1,dark);block(-1.52,0,2.25,.58,h-.2,.018,ink)
 elif r=='F':block(0,0,.14,6.1,2.66,2.55,ink)
 else:
  W,H,L={'0402':(1,.5,.45),'0603':(1.6,.82,.76),'0805':(2,1.25,1.1),'1206':(3.2,1.55,1.36)}.get(fp[-4:],(1,.6,.41))
  if r=='R':L=.32
  block(0,0,.09,W,H,L,'.58 .39 .23' if r=='C' else dark)
  if r!='D':
   for d in [-1,1]:block(d*W*.43,0,.06,W*.17,H+.02,L+.04,metal)
 ss.append(']}')
 (models/(model(o)+'.wrl')).write_text('\n'.join(ss))
def artwork(b):
 avoid=[[],[]]
 def occ(x,y,w,h,z):avoid[z].append((x,y,w,h))
 def free(q,z,pad=.19):
  x,y,w,h=q
  return x-w/2>.55 and x+w/2<99.45 and y-h/2>.55 and y+h/2<79.45 and all(dist(q,p)>pad for p in avoid[z])
 for o in parts.values():
  mesh(o)
  if o.r[0]=='H':occ(*box(o),1)
  occ(*box(o),o.z)
  for p in o.ps:
   if p.d:occ(p.x,p.y,p.w,p.h,1-o.z)
 def line(x,y,X,Y,z=0,w=.16):
  b.append(f'(gr_line(start {x+50} {y+45})(end {X+50} {Y+45})(stroke(width {w})(type solid))(layer "{"FB"[z]}.SilkS"))')
  occ((x+X)/2,(y+Y)/2,abs(X-x)+w,abs(Y-y)+w,z)
 def mark(x,y,z,d=.17):
  b.append(f'(gr_circle(center {x+50} {y+45})(end {x+50+d} {y+45})(stroke(width 0.15)(type solid))(fill solid)(layer "{"FB"[z]}.SilkS"))')
  occ(x,y,d*2+.13,d*2+.13,z)
 def area(x,y,t,s,a,z):
  w=len(t)*s*1.08+.32;h=s*1.3+.21
  return (x,y,h,w) if a else (x,y,w,h)
 label(60.3,4.3,'ATLAS',1.52);label(60.3,6.75,'PD  /  A0',.79)
 label(18.5,31,'ATLAS',2.95,0,1)
 label(16,35,'USB 5G   /   105 W',.96,0,1)
 label(18.5,38,'24 V    6 A    + CENTER',.96,0,1)
 label(18.5,41,'A0      100 x 80',.81,0,1)
 line(5.3,27,26,27,1,.26);line(5.3,43.1,26,43.1,1,.26)
 for a in range(0,360,90):
  for p,q in [((0,2.25),(.78,0)),((.78,0),(0,-2.25))]:
   x,y=rot(*p,a);u,v=rot(*q,a);line(x+5.4,y+34.5,u+5.4,v+34.5,1)
 silk[:]=[(x,y,t.replace('DC   + CENTER','24V  + TIP').replace('PD 1    45W','C1 45W').replace('PD 2    45W','C2 45W'),max(1,s),a,z) for x,y,t,s,a,z in silk]
 for x,y,t,s,a,z in silk:occ(*area(x,y,t,s,a,z),z)
 for o in parts.values():
  r=o.r;f=o.fp;z=o.z
  if r[0] not in 'UQY' and f not in ['LED_0603','D_SMB','D_SMA','Al_6x6','D_0603']:continue
  p=o.ps[0];cx,cy,w,h=box(o)
  candidates=[]
  for i in range(12):
   for sg in [-1,1]:
    candidates.extend([(cx+sg*(w/2+.48),p.y+.22*i),(cx+sg*(w/2+.48),p.y-.22*i),(p.x+.22*i,cy+sg*(h/2+.48)),(p.x-.22*i,cy+sg*(h/2+.48))])
  for x,y in sorted(candidates,key=lambda a:hypot(a[0]-p.x,a[1]-p.y)):
   if hypot(x-p.x,y-p.y)>max(1.6,w*.48):break
   if free((x,y,.43,.43),z,.17):
    mark(round(x,3),round(y,3),z,.138);break
 for o in parts.values():
  if o.r[0] not in 'UQYLF' and o.fp not in ['D_SMB','D_SMA','Al_6x6']:continue
  cx,cy,w,h=box(o);z=o.z
  for j in range(4):
   done=False
   for x,y,a in [(cx,cy-h/2-.95-j*.32,0),(cx,cy+h/2+.95+j*.32,0),(cx-w/2-.97-j*.32,cy,90),(cx+w/2+.97+j*.32,cy,90)]:
    q=area(x,y,o.r,1.0,a,z)
    if free(q,z,.175):label(x,y,o.r,1.0,a,z);occ(*q,z);done=True;break
   if done:break
