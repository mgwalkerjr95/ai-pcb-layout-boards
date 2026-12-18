import json,uuid,csv,collections,math
uid=lambda:str(uuid.uuid4())
root=str(uuid.uuid5(uuid.NAMESPACE_URL,'hub-revA'))
def subst(s):return s.replace('ESD5V0D5B-TP TBD','WE05D5UC').replace('ESDA25P35-1U1M','ESD1LIN24')
p=json.loads(subst(open('parts.json').read()))
f=open('Hub/Hub.kicad_sch','w')
def emit(s):print(s,file=f)
emit(f'(kicad_sch (version 20250114)(generator "eeschema")(uuid "{root}")(paper "A1")(title_block(title "USB 3.2 Gen 1  /  Dual PD source and SD")(rev "A  -  ENGINEERING DRAFT")(company "24 V DC   /   105 W downstream"))(lib_symbols')
def fx(a=1.05,z=''):return f'(effects(font(size {a} {a})){z})'
def prop(k,v,x,y,hide=''):return f'(property "{k}" "{v}" (at {x} {y} 0){fx(1.12,hide)})'
grid={};bom=collections.defaultdict(list)
for ref,(v,l,nn,nm,u) in p.items():
 if l.startswith('Hub:'):nm=dict(zip(nn,nm.values()))
 if ref=='J8':nm=nn
 if ref=='U3':nn['36']='-'
 if ref=='J1':nm={'1':'TIP','2':'SLEEVE','MP':'TAB'}
 if ref in ('J2','J3','J4'):nm={a:('SH' if a=='SH' else 'GND TX+ TX- VBUS CC D+ D- SBU VBUS RX- RX+ GND'.split()[int(a[1:])-1]) for a in nn}
 if ref in ('J6','J7'):nm=dict(zip(nn,'VBUS D- D+ GND RX- RX+ GND TX- TX+ SH'.split()))
 bom[v,l].append(ref)
 rows=max(1,(len(nn)+1)//2);w=10.16 if len(nn)>2 else 3.81;h=(rows+1)*1.27
 emit(f'(symbol "Hub:{ref}" (pin_names(offset 0.7))(in_bom yes)(on_board yes)'+prop('Reference',ref[0],0,h+3.81)+prop('Value',v,0,h+1.27)+f'(symbol "{ref}_0_1"')
 if ref[0]=='C':
  for s in [-1,1]:emit(f'(polyline(pts(xy {s*.635} -1.9)(xy {s*.635} 1.9))(stroke(width 0.38)(type default))(fill(type none)))')
  w=.635
 else:emit(f'(rectangle(start {-w} {h})(end {w} {-h})(stroke(width 0.254)(type default))(fill(type background)))')
 emit(f')(symbol "{ref}_1_1"');pins=[]
 for i,(pin,n) in enumerate(nn.items()):
  s=1 if i>=rows else -1;y=(rows-1-2*(i%rows))*1.27;x=s*(15.24 if len(nn)>2 else 6.35)
  name=nm.get(pin,'~' if ref[0]!='D' else 'K' if i==0 else 'A')
  emit(f'(pin passive line(at {x} {y} {180 if s>0 else 0})(length {abs(x)-w})(name "{name}"{fx()})(number "{pin}"{fx(.92)}))')
  pins.append((x,y,n,pin))
 emit('))');grid[ref]=(h,pins)
emit(')')
def title(s,x,y,size):emit(f'(text "{s}"(exclude_from_sim no)(at {x} {y} 0){fx(size,"(justify left)")})')
title('FORGE    /    USB-C  •  105 W     +     SD',20,23,4)
title('01    HOST  →  U3  →  SD  /  U4  /  PD1  /  PD2          02    U4  →  A1  /  A2          03    V33 = 3.3 V     V12 = 1.2 V     VIN24 = FUSED 24 V',20,34,1.8)
title('P = PD1    Q = PD2    A, B = CDP    U = HOST    S = READER    X = CASCADE      |      DRAFT   /   NOT FOR PRODUCTION',20,41,1.6)
def seq(a,b):
 keys=list(p);return keys[keys.index(a):keys.index(b)+1]
groups=[
 ('01  /  Computer', ['J2']+seq('U1','C6')+seq('D13','D22')),
 ('02  /  SD reader',seq('J5','C19')+seq('H1','H4')),
 ('03  /  Main hub',seq('U3','C34')+seq('C50','C57')),
 ('04  /  CDP hub',seq('U4','C49')+seq('R13','R14')+seq('C58','C63')),
 ('05  /  Type A',seq('J6','C68')+seq('D23','D34')),
 ('06  /  DC rails',seq('J1','C2')+seq('U8','R27')),
 ('07  /  PD1 interface',['J3']+seq('U11','C89')+seq('D35','D44')),
 ('08  /  PD1 supply',seq('U13','R36')),
 ('09  /  PD2 interface',['J4']+seq('U14','C108')+seq('D45','D54')),
 ('10  /  PD2 supply',seq('U16','R45')),
 ('11  /  Control',seq('U17','R58'))]
groups[1][1].extend(seq('U9','R27'));groups[5][1][:]=seq('J1','C2')+seq('U8','R23')+seq('H1','H4');groups[1]=('02  /  SD + logic rails',seq('J5','C19')+seq('U10','R27'))
groups[5][1][:]+=seq('D4','R51');groups[-1]=('11  /  Control',seq('U17','J8')+seq('D6','R58'))
flat=[r for name,rs in groups for r in rs];assert len(set(flat))==len(flat)==len(p)
for i,(name,rs) in enumerate(groups):title(name,29+73*i,54,1.8)
heights=[57]*11
for ref in flat:

 v,l,nn,nm,u=p[ref];h,pins=grid[ref]
 col=next(i for i,(_,rs) in enumerate(groups) if ref in rs);x=round((55+col*73)/1.27)*1.27;y=round((heights[col]+h+6)/1.27)*1.27;heights[col]+=2*h+8.65
 emit(f'(symbol(lib_id "Hub:{ref}")(at {x} {y} 0)(unit 1)(in_bom yes)(on_board yes)(dnp no)(uuid "{u}")'+prop('Reference',ref,x,y-h-4)+prop('Value',v,x,y-h-1.9)+prop('Footprint',l,x,y,'(hide yes)'))
 for a,b,n,pin in pins:emit(f'(pin "{pin}"(uuid "{uid()}"))')
 emit(f'(instances(project "Hub"(path "/{root}"(reference "{ref}")(unit 1)))))')
 for a,b,n,pin in pins:
  X=x+a;Y=y-b;xx=X+(2.54 if a>0 else -2.54)
  if n=='-':emit(f'(no_connect(at {X} {Y})(uuid "{uid()}"))');continue
  emit(f'(wire(pts(xy {X} {Y})(xy {xx} {Y}))(stroke(width 0)(type default))(uuid "{uid()}"))')
  emit(f'(global_label "{n}"(shape passive)(at {xx} {Y} {0 if a>0 else 180}){fx(.93,"(justify "+("left" if a>0 else "right")+")")}(uuid "{uid()}"))')
emit('(sheet_instances(path "/"(page "1"))))');print(max(heights))
out=csv.writer(open('Hub/BOM.csv','w'));out.writerow(['References','Qty','Value / candidate','Footprint','LCSC candidate','Supply review'])
for (v,l),refs in bom.items():
 code={'GL3224-OIY04':'C157357','10k':'C25744','100n':'C1525','1k':'C11702'}.get(v,'')
 out.writerow([' '.join(refs),len(refs),v,l,code,'mechanical' if refs[0][0]=='H' else 'verify inventory and rating' if code else 'unverified / sourcing exception'])

print(heights)
f.close()
lib=open('Hub/Hub.kicad_sch').read().split('(lib_symbols\n')[1].split('\n)\n(text ')[0].replace('(symbol "Hub:', '(symbol "')
open('Hub/Hub.kicad_sym','w').write('(kicad_symbol_lib(version 20241209)(generator "kicad_symbol_editor")\n'+lib+')')
for t,ext in [('sym','kicad_sym'),('fp','pretty')]:
 open('Hub/'+t+'-lib-table','w').write('('+t+'_lib_table(version 7)(lib(name "Hub")(type "KiCad")(uri "${KIPRJMOD}/Hub.'+ext+'")(options "")(descr "PD hub local library")))')
