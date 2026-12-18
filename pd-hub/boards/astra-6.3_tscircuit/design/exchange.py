from layout import *
import sys
dst=sys.argv[1] if len(sys.argv)>1 else 'work/hub'
f=open(dst+'.dsn','w')
def out(s):print(s,file=f)
def um(*xyz):return ' '.join(str(round(x*1000)) for x in xyz)
out('''(pcb hub
 (parser (string_quote ") (space_in_quoted_tokens on) (host_cad tscircuit))
 (resolution um 10)
 (unit um)
 (structure
  (layer top (type signal))
  (layer inner1 (type power))
  (layer inner2 (type power))
  (layer bottom (type signal))
  (boundary (rect pcb -50000 -40000 50000 40000))
  (via VIA450)
  (rule (width 110) (clearance 105) (clearance 300 (type default_smd_boundary)))''')
for n,(layer,*r) in planes.items():out(f'  (plane {n} (rect {layer} {um(*r)}))')
for i,h in enumerate(of('pcb_hole')):
 for layer in layers:out(f"  (keepout H{i} (circle {layer} {um(6.4 if h['hole_diameter']>3 else h['hole_diameter']+.4,h['x'],h['y'])}))")
out(' )\n (placement')
for m in parts:
 r=m['ref'];out(f"  (component PK{r} (place {r} {um(m['x'],m['y'])} front 0))")
out(' )\n (library')
stack={}
for m in parts:
 r=m['ref'];out(f'  (image PK{r}')
 for i,p in enumerate(m['pins']):
  w,h=p['w'],p['h'];d=p['drill']
  k='PAD'+um(w,h,d).replace(' ','x')
  shapes=[]
  for layer in layers if d else ['top']:
   shape=f'circle {layer} {um(w)}' if d and w==h else f'rect {layer} {um(-w/2,-h/2,w/2,h/2)}'
   shapes.append('(shape ('+shape+'))')
  stack[k]=' '.join(shapes)
  out(f"   (pin {k} {i+1} {um(p['x'],p['y'])})")
 out('  )')
stack['VIA450']=' '.join(f'(shape (circle {l} 450))' for l in layers)
for k,v in stack.items():out(f'  (padstack {k} {v} (attach off))')
out(' )\n (network')
classes=collections.defaultdict(list)
for n,pins in term.items():
 out('  (net '+n+' (pins '+' '.join(pins)+'))')
 classes[category(n)].append(n)
for k,ns in classes.items():
 width={'default':110,'gnd':140,'feed':1800,'power':215,'ss':190}[k]
 out(f'  (class {k} {" ".join(ns)} (circuit (use_via VIA450)) (rule (width {width}) (clearance {127 if k=="ss" else 105})))')
out(' )\n (wiring')
if os.path.exists('design/fixed.dsn'):out(open('design/fixed.dsn').read())
out(' ))')
