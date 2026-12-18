from power import *
sheetnames=['Supply','Ports','Hubs','Reader','Source1','Source2','Controller']
titles=['24 V input and shared rails','Computer and USB-A ports','Cascaded SuperSpeed hubs','Full-size SD card reader','USB-C source 1','USB-C source 2','Control and indicators']
subs=['6 A center positive  /  input fuse and reverse protection  /  5.08 V, 1.2 V and 3.3 V','PC_VBUS is sense only  /  U4 strapped as UFP  /  CTL and FLT share an open-drain line on each Type-A port','U5 ports 1 and 2 are internal  /  U6 ports 1 and 2 support BC1.2 CDP  /  unused ports strapped off','U8 switches the reader 5 V rail  /  GL12, GL33 and VUHS are local regulator rails  /  active-low card detect','UCPD1   /   5, 9, 15 V at 3 A or 20 V at 2.25 A   /   TPS 0x74   /   TCPP 0x34   /   SEL high for CC1','UCPD2   /   5, 9, 15 V at 3 A or 20 V at 2.25 A   /   TPS 0x75   /   TCPP 0x35   /   SEL high for CC1','PB6 and PB7 serve the PD bus  /  PA11 and PA12 serve U6  /  SWD target reference is 3.3 V  /  GPIO sinks LED current']
def page(o):
 g=int(o.g[:2])
 if g<=10:return [0,1,2,3,4,2,5,6,5,6,7][g]
 if g==11:return 3 if o.r not in ('C131','C132') else 4
 n=o.ps[0].n
 return 5 if n.startswith('C1') else 6 if n.startswith('C2') else 2
def sheetid(o):return uid('sheet'+str(page(o)))
def ns(o):return f'/{sheetid(o)}/{uid(o.r)}'
stock=json.load(open('stock.json'))
ids={v['lc']:v for xs in stock.values() for v in xs}
res=dict(zip('10.2k 100k 10k 12k 15k 18.7k 1M 2.2k 200k 22 330 45.3k 47k 49.9k 680 909k'.split(),'11660 25741 25744 25752 25756 11476 26083 25879 25764 25092 25104 26980 25792 25897 25130 2936625'.split()))
caps=dict(zip('100n|100n 16V|100n 50V|10n|10u 10V|10u 50V|18p|1n|1u|22u 10V|22u 35V|330p 50V|4.7u 10V|4.7u 35V|47p'.split('|'),'1525 1525 1591 1524 17024 13585 1549 1523 14445 1859 342620 1535 1705 76716 1567'.split()))
def update():
 for o in parts.values():
  if o.r.startswith('H'):continue
  if o.r[0] in 'RC' and o.v==o.mpn:
   o.lc='C'+(res if o.r.startswith('R') else caps)[o.v];o.mpn=ids[o.lc]['name']
  else:
   ks=[k for k in ids.values() if k['name']==o.mpn]
   if ks:
    o.lc=next((k['lc'] for k in ks if k['stock']>0),ks[0]['lc'])
   if o.mpn=='12401548E4-2A':o.lc='C5189618'
   if o.mpn=='BZT52C12T':o.lc='C2993013'
   if o.mpn=='TPD1E01B04DPYR':o.lc='C779389'
  if o.r[0]=='U':o.v=o.mpn
  if o.r=='J7':o.v='DM1AA-SF-PEJ(82)'
  if not o.lc:print('unmatched',o.r,o.mpn)
update()
def refit(o):
 geom=[]
 for p,(i,x,y,w,h,d) in zip(o.ps,o.geom):
  if o.r in ('J2','J5','J6'):
   if i.startswith('B'):d=.35
   if d==(.95,.65):d=w=h=.77
  if o.r in ('U4','U5','U6') and i!=o.ps[-1].i:
   if o.r=='U4':
    if h>w:y+=copysign(.069,y)
    else:x+=copysign(.069,x)
   if w>h:h=.25
   else:w=.25
  if o.r=='R11':
   o.v='900k';o.lc='C55585693';o.mpn=ids[o.lc]['name'];o.x=47.53;o.y=12.175;o.body=(2.2,.82);o.fp='R_0603';x=copysign(.735,x);w=.68;h=.78
  if o.fp=='X1SON_DPY':
   o.v='0.2p';o.lc='C3705129';o.mpn=ids[o.lc]['name']
  geom.append((i,x,y,w,h,d))
  p.s=x;p.t=-y if o.z else y;u,v=rot(x,p.t,o.a);p.x=round(u+o.x,5);p.y=round(v+o.y,5);p.d=d;p.w,p.h=(h,w) if o.a%180 else (w,h)
 o.geom=geom
for o in parts.values():refit(o)
for key in ('J3','J4'):
 o=parts[key];o.mpn=o.v='483930003';o.lc='C3197928'
for key in ('J2','J5','J6'):
 o=parts[key];o.mpn=o.v='12401548E4#2A'
 for k,(i,x,y,w,h,d) in enumerate(o.geom):
  if i in ('A5','A8'):
   o.geom[k]=(i,x,y-.025,w,h-.05,d)
   o.ps[k].h-=.05;o.ps[k].y+=.025 if key=='J2' else -.025
for key in ('D9',):
 o=parts[key];o.y-=.82
 for p in o.ps:p.y-=.82
