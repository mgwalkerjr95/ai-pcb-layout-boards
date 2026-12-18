from planes import *
def mini(ls,objs,sp,selfc=False):
 T=STRtree([a for a,n,k in objs])
 def find():
  for a,n,k in ls:
   for j in T.query(a.buffer(sp)):
    b,m,z=objs[j]
    if ((selfc and z!=k)or (not selfc and n!=m)):yield round(a.distance(b),6),k,z
 return min(find(),default=['>',sp])
def pn(p):return p['ref']+'.'+p['num']
def drill(p):
 a={**p,'s':'oval'};a['W'],a['H']=p['D'];return geom(a)
def nm(p):return p['n'] if p['n']!='-' else pn(p)
pp=[p for a in parts.values()for p in a['pads']]
for l in [0,1]:
 pads=[(geom(p),nm(p),pn(p))for p in pp if (p['b']==l or p['d']) and p['num']]
 print('pad edge',l,mini(pads,pads,.3,True))
pth=[(drill(p),nm(p),pn(p)) for p in pp if p['D'] and p['num']]
npth=[(drill(p),nm(p),pn(p))for p in pp if p['D'] and not p['num']]
td=[(Point(x,y).buffer(d/2),n,str([x,y,n]))for n,x,y,w,d in vias]
co=[(LineString([(x,y),(X,Y)]).buffer(w/2),n,str([x,y,n]))for n,l,w,x,y,X,Y in tracks]+[(Point(x,y).buffer(w/2),n,str([x,y,n]))for n,x,y,w,d in vias]+[(geom(p),nm(p),pn(p))for p in pp if p['num']]+[(geo,n,f'{n} zone {b}')for (n,b),geo in planes.items()]
print('pth - copper',mini(pth,co,.46))
print('npth - copper',mini(npth,co,.46))
print('via - copper',mini(td,co,.32))
print('hole - hole',mini(td+pth+npth,td+pth+npth,.37,True))
print('via holes to pth/npth',mini(td,pth+npth,.6,True))
print('min pad ring for PTH', min(min(x-y for x,y in zip([p['W'],p['H']],p['D']))/2 for p in pp if p['D'] and p['num']))
print('vias in surface lands',sum(any(t[1]==n and t[0].distance(Point(x,y))<.0001 for t in padsall) for n,x,y,w,d in vias) if (padsall:=[(geom(p),nm(p))for p in pp if not p['D']]) else 0)
