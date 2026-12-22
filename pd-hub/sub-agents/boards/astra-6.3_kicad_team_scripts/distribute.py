from engine import *
from finish import padgeom
import shapely as sh
from shapely.strtree import STRtree
from powerzones import make_zones
def extra(vias,ss):
    obs=[];nets=[]
    for b in pads:
        obs.append(padgeom(b));nets.append(b.net)
    for n,x,y in vias:
        obs.append(sh.Point(x,y).buffer(.225));nets.append(n)
    for n,x,y,u,v,z,w in ss:
        obs.append(sh.LineString([(x,y),(u,v)]).buffer(w/2));nets.append(n)
    tree=STRtree(obs)
    def safe(n,x,y):
        p=sh.Point(x,y)
        if any((nets[i]!=n and p.distance(obs[i])<.326) or (i<len(pads) and pads[i].drill and p.distance(obs[i])<.55) for i in tree.query(p.buffer(.56))):return False
        return all(math.hypot(x-a,y-b)>.5999 for _,a,b in vias)
    def insert(n,x,y,size=.15):
        for a,b in [(0,0),(-size,0),(size,0),(0,size),(0,-size)]:
            if safe(n,x+a,y+b):
                vias.append((n,rnd(x+a),rnd(y+b)));return True
    for b in pads:
        if b.net=='GND' and b.p.ref.startswith('U') and min(b.w,b.h)>=1.2:
            dx=int(b.w/1.0);dy=int(b.h/1.0)
            for i in range(dx):
                for j in range(dy):
                    insert('GND',b.x+b.w*((i+.5)/dx-.5),b.y+b.h*((j+.5)/dy-.5))
        if b.key in ('L101.2','L102.2','C102.1','C104.1','C105.1','C106.1','C107.1','C108.1','C110.1','C115.1','C116.1','C122.1','C125.1','C605.1','C606.1','C607.1','C705.1','C706.1','C707.1'):
            for i in range(max(1,int(b.h/.77))):
                y=b.y+b.h*((i+.5)/max(1,int(b.h/.77))-.5)
                insert(b.net,b.x,y)
        if b.net=='+1V2' and b.p.ref.startswith('C2'):
            insert(b.net,b.x,b.y,.23)
    for x in [39,61]:
        for u,v in [(1.0,68.55),(1.6,68.75),(1.8,69.4),(2.4,69.5),(1.1,69.3)]:
            insert('+5V',x+u,v)
    for n,x,y in list(vias):
        if n not in ['+5V','VIN','C1_VBUS','C2_VBUS','C1_RAW','C2_RAW','C1_PRE','C2_PRE','C1_OUT','C2_OUT','A1_VBUS','A2_VBUS']:continue
        for i in range(8):
            u=round(x+.68*math.cos(i*math.pi/4),2);v=round(y+.68*math.sin(i*math.pi/4),2)
            if min(u,v,100-u,80-v)<.6:continue
            if safe(n,u,v):
                vias.append((n,u,v))
                for z in (0,1):ss.append([n,x,y,u,v,z,.32])
                break
    for n,points in [('C1_VBUS',[(7.8,68.2),(8.5,68.2),(8.5,68.9),(8.5,69.6),(10.35,69.65),(10.5,69),(11,68.9),(15.4,57.0),(15.4,57.7),(15.4,56.4)]),('C2_VBUS',[(92.2,68.2),(91.5,68.2),(91.5,68.9),(91.5,69.6),(91.1,69.65),(90.5,69),(90,68.9),(89.5,57),(89.5,57.7),(89.5,56.4)]),('GND',[(x,y) for x in (8,82.1) for y in (46.3,47.1,47.9,48.7)])]:
        for a,b in points:insert(n,a,b,.20)
    # Return path stitching for SuperSpeed transitions
    for n,x,y in list(vias):
        if not re.search('_[PN]$',n):continue
        if any(k=='GND' and math.hypot(x-a,y-b)<1.25 for k,a,b in vias):continue
        for r in (.8,1.0,1.2,1.5):
            if any(insert('GND',x+r*math.cos(i*math.pi/8),y+r*math.sin(i*math.pi/8),0) for i in range(16)):break
def planes():
    z=make_zones()
    def pour(n,pts,pr,layer='In2.Cu',cl=.21):
        nonlocal z
        z+=zone(n,layer,pts,pr,cl)
    pour('+1V2',[(20,2),(26,2),(46,22),(46,32),(63,42),(64,54),(52,54),(33,35),(33,27),(20,14)],19)
    pour('+5V',[(1.8,23),(8.8,23),(21,35.2),(24,35.2),(42,53.2),(48,56),(63.8,56),(65.5,58.5),(65.5,71),(59,71),(59,65),(44,65),(44,71),(37,71),(37,62),(13,38),(6,38),(1.8,33.8)],18)
    pour('VIN',[(10,19),(25.8,19),(32,25.2),(32,35.5),(51.5,55),(65,55),(65,43),(84,43),(84,58),(68,58),(68,55.6),(45.7,55.6),(24.4,34.3),(21.4,34.3),(10,22.9)],16)
    pour('VIN',[(15.5,18.5),(21.5,18.5),(21.5,26),(9,38.5),(9,57.5),(2.8,57.5),(2.8,39),(15.5,26.3)],10,'B.Cu',.2)
    # Broad back-side connection to the second converter
    pour('VIN',[(17.2,21),(26,21),(44,39),(70,39),(80.5,49.5),(80.5,58),(76,58),(76,51),(68,43),(41,43),(17.2,25.2)],11,'B.Cu',.24)
    for x in (39,61):
        pour('+5V',[(x+.62,68.2),(x+3.1,68.2),(x+3.1,70.4),(x+.62,70.4)],27,'B.Cu',.13)
    return z+boost()
def boost():
    extra=''
    # Reinforce current path to the row of port switches, avoiding B-side SS channels
    for layer in ['In2.Cu','B.Cu']:
        extra+=zone('+5V',layer,[(34,61),(43,55.4),(63.5,55.4),(68,59.9),(68,70.3),(35,70.3)],21,.21 if layer=='In2.Cu' else .25)
    for x,n in [(39,'A1_VBUS'),(61,'A2_VBUS')]:
        for layer in ('F.Cu','B.Cu'):
            extra+=zone(n,layer,[(x-4,67),(x-.5,67),(x-.5,77),(x-4,77)],32,.14)
    # Split the connector feed between front and rear copper
    for layer in ('F.Cu','B.Cu'):
        extra+=zone('C1_VBUS',layer,[(13.9,56.1),(16.6,56.1),(16.6,61),(11,66.6),(11,68),(15.6,70.2),(15.6,74),(10.7,74),(5.7,69),(5.7,65.2),(13.9,60)],25,.23)
        extra+=zone('C2_VBUS',layer,[(88,56.1),(91.3,56.1),(94.2,59),(94.2,69.8),(90,74),(84.3,74),(84.3,70.2),(90,68.1),(90,64.8),(88,62.8)],25,.23)
    return extra
