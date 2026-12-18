p='design/parts.py'
s=open(p).read().replace("for k,a in library.items():","""lookup.update({'10u 50V':'C380537','10u 35V':'C380537','SMBJ20A':'C5331104','SMBJ5.0A':'C83333','INA190A2IDCKR':'C2870223','25MHz CL10pF 20ppm':'C54561352','15p':'C1548','1uH 3A':'C17688895'})
library['C17688895']=dict(mfr='BWVF003030151R0M00',package='3030')
for k,a in library.items():""").replace("if v in lookup and (m['pkg']=='0402' or m['ref'][0]!='R')","if v in lookup and (m['pkg']=='0402' or m['ref'][0]!='R')")
open(p,'w').write(s)
p='design/layout.py'
s=open(p).read()
s+="""
def apply_stock():
 if not os.path.exists('design/sourcing.json'):return
 codes=json.load(open('design/sourcing.json'))
 for component in sources.values():
  if component['name'] in codes:component['supplier_part_numbers']={'jlcpcb':[codes[component['name']]]}
apply_stock()
"""
open(p,'w').write(s)
p='index.circuit.tsx'
s=open(p).read().replace('import widths from "./design/widths.json"','import sourcing from "./design/sourcing.json"').replace('const props={name:m.ref,pcbX','const code=(sourcing as Record<string,string>)[m.ref] ?? m.code\n const props={name:m.ref,pcbX').replace('m.code?{jlcpcb:[m.code]}','code?{jlcpcb:[code]}').replace('schWidth={(widths as Record<string,number>)[m.ref]} ','').replace('viaPadDiameter:0.45','viaPadDiameter:0.4')
open(p,'w').write(s)
