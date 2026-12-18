# trim converter 3V3 output capacitor placement against socket border
a=parts['C95'];a['y']-=.12
for p in a['pads']:p['Y']-=.12
# remove tiny overlapping kinks
for seg in tracks[:]:
 n,b,w,x,y,u,v=seg
 if n==B and b==0 and w==.8 and (x,y)==(27.6,54):
  tracks.remove(seg)
 if n==B and b==0 and w==.8 and (x,y)==(27.55,53.95):
  tracks.remove(seg);tr(B,.67,(27.6,54),(26.4,53.95))
 if n==M and b==1 and (x,y)==(20.2,1.85):tracks.remove(seg)
for t,x in enumerate([61,84]):
 for j,sg in enumerate('PN'):
  n=f'C{t+1}D_'+sg
  fin=(59.55,62.65 if j else 63.05) if not t else ((82.69,62.63) if j else (82.41,62.91))
  for a in tracks[:]:
   nn,l,w,xx,yy,uu,vv=a
   if nn!=n:continue
   if max(yy,vv)>63.065 or (min(yy,vv)>62.36 and ((t and min(xx,uu)>82.35) or (not t and min(xx,uu)>59.54))):tracks.remove(a)
  for a in vias[:]:
   if a[0]==n and a[2]>62.23 and (j==0 or abs(a[2]-73.88)>.001):vias.remove(a)
  d=1 if j else -1
  tr(n,.2,fin,(x-.64+.16*d,62.85-.20*d),(x+.145*d,63.49-.20*d),b=1)
  tr(n,.16,(x+.145*d,63.49-.20*d),(x+.145*d,64.84),(x+.2*d,65.2),b=1)
  tr(n,.25,(x+.2*d,65.2),(x+.2*d,69.8),(x+.2*d,70.51),b=1)
  if j==0:
   via(n,x-.25,70.69,.4)
   tr(n,.2,(x-.2,70.51),(x-.25,70.69),b=1)
   tr(n,.23,(x-.25,70.69),(x-.5,71.9),(x-.5,72.59),(x+.25,73.34),(x+.25,73.88))
  else:
   via(n,x+.5,72.59,.4)
   tr(n,.23,(x+.2,70.51),(x+.5,71.9),(x+.5,72.59),(x-.25,73.34),(x-.25,73.88),b=1)
tracks[:]=[a for a in tracks if not(a[0]==G and a[1]==0 and a[3:5] in [(83.15,70.25),(83.5,70.6)])]
vias[:]=[a for a in vias if a[1:3]!=(83.15,70.25)]
via(G,83.15,70.25,.41,.2)
tr(G,.22,(83.15,70.25),(83.34,70.06),(84.47,70.06),(85.01,70.6),(85.35,70.6))
p='PCD_P'
tracks[:]=[a for a in tracks if not (a[0]==p and (a[1]==0 and 9<a[4]<19 and a[6]<20 or a[1]==1 and a[3]>=48.05 or a[1]==1 and a[3]==47.8 and a[4]==6))]
vias[:]=[a for a in vias if a[1:3]!=(50.9,9.9)]
tr(p,.155,(47.8,9.2),(47.8,9.49),(48.49,10.18),(48.71,10.18),(49.7,11.17),(49.7,14.13),(49.35,14.48),(49.35,15.61),(50.9,17.1),(50.9,17.72),b=1)
via(p,50.9,17.72,.4)
tr(p,.2,(50.9,17.72),(50.45,18.17),(50.45,18.65))
vias[:]=[a for a in vias if a[1:3]!=(50.62,17.65)]
via(G,51.75,18.05,.40)
tracks[:]=[a for a in tracks if not (a[0]=='SCL' and a[1]==1 and a[3:5] in [(52.9,16.55),(49.35,16.55),(49.25,16.45),(49.05,16.65)])]
readrouting('work/scl')

tracks[:]=[('PC_SNS',*t[1:]) if t[0]=='PC_DET' and t[3]<44.2 else t for t in tracks if not(t[0]=='PC_DET' and t[3:5]==(43.2,17.25))]
vias[:]=[('PC_SNS',*v[1:]) if v[0]=='PC_DET' and v[1]<44.2 else v for v in vias]
exec(open('work/dcadjust.py').read())
for i,(n,l,w,x,y,X,Y) in enumerate(tracks):
 if l:continue
 if (x,y) in [(46.1,29.2),(46.1,29.5),(45.7,15.85),(64.25,48),(45.4,38.1),(52,34.7),(51.5,34.7),(57.7,50.85),(57.7,50.5),(50.95,32.3),(51.3,32.3),(46.9,13.5),(46.9,13.7)]:
  tracks[i]=(n,l,.34 if w==.39 else .14,x,y,X,Y)
tracks[:]=list(dict.fromkeys(tracks))
vias[:]=[(n,57.25,71.82 if y==72.35 else 74.22,w,d) if (n,x,y) in [('GND',57.3,72.35),('GND',57.3,73.9)] else (n,x,y,w,d) for n,x,y,w,d in vias]
tracks[:]=[(n,b,w,57.25,71.82 if y==72.35 else 74.22,u,v) if (n,x,y) in [('GND',57.3,72.35),('GND',57.3,73.9)] else (n,b,w,x,y,u,v) for n,b,w,x,y,u,v in tracks]
