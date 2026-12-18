from book import *
def rework():
 for j,x in enumerate([54,78]):
  p='C'+str(j+1);n=p+'_BUS'
  fix[:]=[t for t in fix if not(t[0]==n and t[1]==3 and t[2]==.97)]
  # as close to the USB-C body as possible, staying outside SS traces
  path(n,2,.67,[(x+1.2,71.84),(x+1.2,71.45),(x+1.62,71.03),(x+2.25,71.03),(x+3.18,70.1)])
  path(n,2,.97,[(x+3.18,70.1),(x+14.45,70.1),(x+15,70.65)])
  for t in fix:
   if t[0]==n and t[1]==3 and t[2]==.15:
    i=fix.index(t);fix[i]=(t[0],2,*t[2:])
  cc=p+'CC1'
  fix[:]=[t for t in fix if not (t[0]==cc and t[1]==3) and not (t[0]==G and (t[3:5] in [(78.2,68),(78.5,67.7),(79.1,68.3)]))]
  vfix[:]=[v for v in vfix if not (v[0]==cc and v[1]<x+1 or (v[0]==G and v[1]==78.2 and v[2]==68))]
  for i,(m,u,v,d) in enumerate(vfix):
   if v==67.1:vfix[i]=(m,u,v,.4)
  if j:via(G,79.05,69,.4)
  for i,(m,z,w,u,v,U,V) in enumerate(fix):
   if m=='V5' and z==3 and u==51 and v==66.2:fix[i]=(m,z,.72,u,v,U,V)
  path(cc,0,.17,[((54.2 if not j else 78.6),68.4 if not j else 68.5),(x,68.2 if not j else 67.9),(x,67.74)])
  via(cc,x,67.74,.4)
  path(cc,3,.112,[(x,67.74),(x,66.91),(x+.18,66.73),(x+1.35,66.73),((56.8 if not j else 80.7),68.18 if not j else 68.08),((56.8 if not j else 80.7),68.9 if not j else 68.4)])
 for i,(n,z,w,x,y,X,Y) in enumerate(fix):
  for u,v in [(50,7.46),(54,72.54),(78,72.54)]:
   if min(abs(y-v),abs(Y-v))>1.0 or min(abs(x-u),abs(X-u))>3.7:continue
   if n in ('PCT2_P','PCT2_N','PCR1_N','PCR1_P','C1T2_P','C1T2_N','C2T2_P','C2T2_N','C1R1_N','C1R1_P','C2R1_N','C2R1_P') and max(abs(y-v),abs(Y-v))<.96:
    fix[i]=(n,z,.19,x,y,X,Y)
   if n in ('PCCC2','C1CC2','C2CC2','C1D_P','C1D_N','C2D_P','C2D_N','PCD_P','PCD_N'):
    fix[i]=(n,z,min(w,.1 if z==3 else .125),x,y,X,Y)
   if n in ('C1_BUS','C2_BUS') and z==2 and w==.67:fix[i]=(n,z,.64,x,y,X,Y)
 def adjust(n,z,x,y):
  if n=="PC_LED" and x==46.5 and y in (12,13.4):x=46.08
  if n=="GND" and (x,y)==(48.53,12.86):y=12.88;x-=.01
  if n=='PCCC1' and (x,y)==(48.1,13.6):y-=.06
  if n=='GND':
   if (x,y)==(49.2,8.7):y+=.065
   if y==71.2 and x in (53.4,54.6,77.4,78.6):y-=.015
  if n=='PCD_P' and z==3 and x==50.3 and 7.2<=y<=7.5:x-=.045
  if n=='PCD_N' and z==1 and x==49.7 and 7.2<=y<=7.5:x+=.045
  return (round(x,5),round(y,5))
 for i,(n,z,w,x,y,X,Y) in enumerate(fix):
  if n=='V1V2' and z==0 and w==.16 and ((x,y) in [(47.1,28.1),(46.9,28.1),(32.9,53),(33,52.9)]):w=.14
  if n=='V5' and z==0 and y==16.2 and X<=47.5:w=min(.23,w)
  if n=='PC_DET' and z==0:w=.1
  fix[i]=(n,z,w,*adjust(n,z,x,y),*adjust(n,z,X,Y))
 for i,(n,x,y,d) in enumerate(vfix):vfix[i]=(n,*adjust(n,-1,x,y),d)
 for i,(n,x,y,d) in enumerate(vfix):
  if n=='GND' and y==72 and x in (65.8,89.8):vfix[i]=(n,x,71.18,d)
  if n=='GND' and y==71.185 and x in (53.4,54.6,77.4,78.6):vfix[i]=(n,x,71.135,d)
 for i,(n,z,w,x,y,X,Y) in enumerate(fix):
  if n=='GND' and y==71.185 and x in (53.4,54.6,77.4,78.6):fix[i]=(n,z,w,x,71.135,X,Y)
  if n=='V5' and x==36.8 and y==16.2:
   fix[i]=(n,z,.8,x,y,46.8,16.2)
   path(n,z,.23,[(46.8,16.2),(X,Y)])
  if n=='C2_BUS' and z==1 and x==93 and X==93:fix[i]=(n,z,w,x,y,93,73.05)
  if n=='C2_BUS' and z==1 and x==93 and X==91:fix[i]=(n,z,w,93,73.05,89.45,76.6)
  if n=='C2_BUS' and z==1 and x==91 and y==76.6:fix[i]=(n,z,w,89.45,76.6,X,Y)
 for i,(n,z,w,x,y,X,Y) in enumerate(fix):
  if n=='C2EN' and z==1 and x==87.9:fix[i]=(n,z,w,x,y,88.46,70.74)
  if n=='C2EN' and z==1 and x==89 and y==70.2:
   fix[i]=(n,z,w,88.46,70.74,88.46,69.9)
   path(n,z,w,[(88.46,69.9),(89,69.36),(X,Y)])
  if n=='GND' and x==91 and y==74.3:fix[i]=(n,z,w,90.42,74.1,X,Y)
 for i,(n,x,y,d) in enumerate(vfix):
  if n=='GND' and x==91 and y==74.3:vfix[i]=(n,90.42,74.1,d)
