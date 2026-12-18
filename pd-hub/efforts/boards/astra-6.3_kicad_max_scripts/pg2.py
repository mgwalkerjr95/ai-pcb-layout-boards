from board import *
readrouting("work/result")
exec(open('work/patch.py').read())
import shapely as sh
from shapely.geometry import Polygon
fp_zones=collections.defaultdict(list)
for k in open('Quay/Quay.kicad_pcb').read().split('\n\t(zone\n')[1:]:
 s0,*fp=k.split('(filled_polygon')
 n=re.search('net "([^"]+)"',s0)[1];l={'F.Cu':0,'B.Cu':1,'In1.Cu':2,'In2.Cu':3}[re.search('layer "([^"]+)"',s0)[1]]
 for f in fp:
  pts=[(float(xx)-95,float(yy)-60) for xx,yy in re.findall(r'\(xy ([.\d]+) ([.\d]+)\)',f.split('\n\t\t)')[0])]
  if len(pts)>=3:fp_zones[(n,l)].append(Polygon(pts).buffer(0))
planes={key:sh.union_all(geo)for key,geo in fp_zones.items()}
if __name__=='__main__':
 for key,geo in planes.items():
  print(key,'area',round(geo.area,3), 'regions',sorted([round(i.area,1) for i in sh.get_parts(geo)],reverse=True)[:6])
 for l in [0,1]:
  rr=max(sh.get_parts(planes[(G,l+2)]),key=lambda a:a.area).buffer(-.125)
  for n in ssid:
   for s in ['_P','_N']:
    name=n+s
    ln=sh.union_all([LineString([(x,y),(X,Y)])for m,b,w,x,y,X,Y in tracks if m==name and b==l])
    if ln.is_empty:continue
    holes=sh.union_all([Point(x,y).buffer(.62)for m,x,y,w,d in vias if m[:-2]==n])
    gaps=ln.difference(rr).difference(holes)
    if gaps.length>.0001:print('GAP', name,l,round(gaps.length,3),tuple(round(v,3)for v in gaps.bounds))
