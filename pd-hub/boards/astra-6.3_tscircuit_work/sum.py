import json,glob
for i in glob.glob('ref/C*.json'):
 a=json.load(open(i))['results']
 if not a:continue
 a=a[0]
 if a['package'] in ['0402','0603','0805']:print(a['mfr'],a['lcsc'],a['stock'],a['description'][:33])
