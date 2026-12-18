import json,re
d=json.load(open('parts.json'));s=open('base.kicad_pcb').read();t=open('pads').read()
for r,k in [('U5','A'),('U6','B')]:
 a=d[r];a[2]['3']=k+'OUT';a[2]['5']='V5';a[3]['3']='IN+';a[3]['5']='VS'
 i=s.index('(property "Reference" "'+r+'"');j=s.index('\n\t)',i)
 s=s[:i]+s[i:j].replace('(net "V5")','(net "Z")').replace('(net "'+k+'OUT")','(net "V5")').replace('(net "Z")','(net "'+k+'OUT")')+s[j:]
 t=re.sub(r'^V5 (.* '+r+' 3)$',k+r'OUT \1',t,flags=re.M)
 t=re.sub('^'+k+'OUT (.* '+r+' 5)$',r'V5 \1',t,flags=re.M)
open('pads','w').write(t);open('base.kicad_pcb','w').write(s)
json.dump(d,open('parts.json','w'))
