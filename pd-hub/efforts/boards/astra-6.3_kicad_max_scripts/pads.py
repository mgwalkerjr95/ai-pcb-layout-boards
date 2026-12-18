# Increase fine-pitch land widths for standard fabrication. Retain narrower paste apertures.
for a in parts.values():
 for p in a['pads']:
  if a['fp']=='DPY-2':
   p['w']=.25
  if a['ref'] in ['U1','U2','U3','U7'] and min(p['w'],p['h'])<.25:
   p['s']='oval'
   horiz=p['w']>p['h']
   p['pst']=p['h' if horiz else 'w']
   p['h' if horiz else 'w']=.25
   if False and int(p['num']) in (1,10,11,15,16,25,26,30):
    p['w' if horiz else 'h']=.44
    key='x' if horiz else 'y';p[key]+=math.copysign(.03,p[key])
    tx,ty=rot(p['x'],p['y'],a['r']);p['X']=round(a['x']+tx,6);p['Y']=round(a['y']+ty,6)
  p['W'],p['H']=(p['h'],p['w']) if a['r']%180 else (p['w'],p['h'])
tracks[:]=[(n,l,.245 if w==.25 and n[:-2] in ssid else w,x,y,X,Y) for n,l,w,x,y,X,Y in tracks]
