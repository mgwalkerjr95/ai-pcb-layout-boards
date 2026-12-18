import json
d=json.load(open('parts.json'));s=open('base.kicad_pcb').read()
for k in ['J1','J5','J6','J7']:
 l=d[k][1];m='Hub:'+l.split(':')[1];d[k][1]=m;s=s.replace(l,m)
json.dump(d,open('parts.json','w'));open('base.kicad_pcb','w').write(s)
