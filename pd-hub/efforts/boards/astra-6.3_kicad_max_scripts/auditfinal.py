from planes import *
import xml.etree.ElementTree as ET,io
def reportCSV(f,rows):
 with open(f,'w',newline='',encoding='utf-8-sig')as h:csv.writer(h).writerows(rows)
def key(r):return r[0],int(r[1:])
doc=ET.parse('work/wires.xml')
com={t.get('ref'):t for t in doc.findall('.//components/comp')}
wire={n.get('name'):{(t.get('ref'),t.get('pin')) for t in n.findall('node')}for n in doc.findall('.//nets/net')}
for n,pp in npads.items():assert wire[n]=={(p['ref'],p['num'])for p in pp},n
assert wire['PCVB']=={('J2',q) for q in ['A4','B4','A9','B9']}|{('U4','2'),('C31','1'),('D1','1'),('R16','2'),('R67','1')}
assert all('GND' in wire and ('U3',str(i)) in wire[G] for i in [4,12,22,29])
posrefs=set(i['Ref']for i in csv.DictReader(open('build/Assembly/positions.csv')))
assert posrefs=={r for r in parts if r[0]!='H'}
group=collections.defaultdict(list)
for r in sorted(posrefs,key=key):
 a=parts[r]
 c=com[r];fields={v.get('name'):v.text for v in c.findall('fields/field')}
 assert a['mpn']==fields['MPN'] and a['lid']==fields['LCSC'] and a['val']==c.findtext('value') and c.findtext('footprint')=='Quay:'+a['fp'],r
 group[a['val'],a['mpn'],a['fp'],a['lid']].append(r)
header=['Designators','Qty','Value','Manufacturer part number','Footprint','JLCPCB part','Library','JLC listed quantity','Overseas count','Status for one board','Part page','Assembly note']
rows=[header];ex=[header];basic=[['Comment','Designator','Footprint','LCSC Part #']]
for (v,m,f,l),refs in group.items():
 info=json.load(open('work/stock/'+l))
 assert m==info[2]
 count=int(info[4]);notes=[]
 if refs[0]=='J1':notes.append('Center positive, 2.5 mm center pin. Source externally')
 if refs[0]=='J3':notes.append('Low quantity, Molex NRND. Confirm allocation before release')
 if f in ['AL8','TAN_B']:notes.append('Positive pad 1')
 if f=='D_0603L':notes.append('Cathode pad 1. '+', '.join(r+' '+parts[r]['note'] for r in refs))
 if f=='DPY-2':notes.append('Pin 1 I/O, pin 2 GND')
 if f.startswith('Molex_105450'):notes.append('SMT contacts and plated shell slots')
 if f in ['Kycon_8A','Molex_48393','HDR5_2.54']:notes.append('Through-hole')
 stat='Zero listed' if count==0 else 'Below quantity' if count<len(refs) else 'Low quantity' if count<5*len(refs) else 'Listed'
 rows.append([', '.join(refs),len(refs),v,m,f,l,'Basic' if info[6]=='base' else 'Extended',count,info[5],stat,info[1],'. '.join(notes)])
 if stat!='Listed':ex.append(rows[-1])
 basic.append([v,','.join(refs),f,l])
reportCSV('BOM.csv',rows);reportCSV('Stock-exceptions.csv',ex);reportCSV('build/Assembly/JLC-BOM.csv',basic)
reportCSV('checks/Pin-map.csv',[['Reference','Pin','Pin name','Net','Side','Board X from left (mm)','Board Y from top (mm)']]+[[p['ref'],p['num'],p['name'],p['n'] if p['n']!='-' else 'NC','Rear' if p['b'] else 'Front',p['X'],p['Y']]for r in sorted(posrefs,key=key)for p in parts[r]['pads']if p['num']])
def signet(n):
 seg=[t for t in tracks if t[0]==n]
 return sum(math.dist(t[3:5],t[5:])for t in seg),sum(t[0]==n for t in vias),set(t[1] for t in seg)
def members(n):return ' / '.join(p['ref']+'.'+p['num']+' '+p['name'] for p in npads[n] if p['ref'][0]!='D')
def gap(n):
 gaps=0
 for b in [0,1]:
  ln=sh.union_all([LineString([(x,y),(X,Y)]) for m,l,w,x,y,X,Y in tracks if m==n and b==l])
  if ln.is_empty:continue
  launch=sh.union_all([Point(x,y).buffer(w/2+.2)for m,x,y,w,d in vias if m==n]+[geom(p).buffer(.18)for p in npads[n] if p['d']])
  gnd=max(sh.get_parts(planes[(G,b+2)]),key=lambda a:a.area)
  gaps+=ln.difference(gnd).difference(launch).length
 return round(gaps,5)
lanes=[['SuperSpeed section','P endpoints','N endpoints','P (mm)','N (mm)','Abs skew (mm)','Vias P','Vias N','Route layers','P + N outside GND projection excluding own launches (mm)','Swapped at']]
for n in ssid:
 a,b=n+'_P',n+'_N';x,i,l=signet(a);y,j,h=signet(b)
 assert i==j and l==h
 lanes.append([n,members(a),members(b),round(x,4),round(y,4),round(abs(x-y),4),i,j,' + '.join(['F.Cu','B.Cu'][m]for m in sorted(l)),gap(a)+gap(b),','.join((next(p['ref'] for p in npads[a] if p['ref'].startswith('J')) if r=='J' else r) for k,r in swaps if k==n)])
reportCSV('checks/SuperSpeed.csv',lanes)
runs=[['Link','Direction','Mux leg','Sections','P (mm)','N (mm)','Signed P minus N (mm)','Changes of layer per conductor']]
for root0 in ['PC','SD','A1','A2','LINK','C1','C2']:
 for d in ['T','R']:
  n=root0+d
  head=([n+'0']if n+'0' in ssid else [])+[n]
  for branch in (['1','2'] if root0 in ['PC','C1','C2'] else ['']):
   z=head+([n+'X'+branch]if branch else [])
   pol=1;px=ny=v=0
   for k in z:
    x,i,l=signet(k+'_P');y,j,h=signet(k+'_N')
    if pol<0:x,y=y,x
    px+=x;ny+=y;v+=i
    if any(kn==k for kn,_ in swaps):pol*=-1
   runs.append([root0,d,branch,' + '.join(z),round(px,4),round(ny,4),round(px-ny,4),v])
reportCSV('checks/Paths.csv',runs)
print('parts,groups,exceptions',len(posrefs),len(group),len(ex)-1,[(i[0],i[9])for i in ex[1:]])
print('via,tracks,nets,NC marked',len(vias),len(tracks),len(npads),len(wire)-len(npads))
print('gap',sum(row[9] for row in lanes[1:]),'max segment skew',max(row[5] for row in lanes[1:]),'count',len(ssid))
print('paths',len(runs)-1,'max skew',max(abs(row[6]) for row in runs[1:]),'longest',max(max(row[4:6]) for row in runs[1:]))
