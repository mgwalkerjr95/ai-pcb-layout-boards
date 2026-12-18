from fp import *
for c in sys.argv[1:]:
 a=data(c)['packageDetail']['dataStr']
 print(c,a['head'].get('x'),a['head'].get('y'),a['BBox'])
 for i in a['shape']:
  if i.startswith(('PAD','HOLE')):
   s=i.split('~')
   if s[0]=='HOLE':print(i[:80]);continue
   print(s[8],s[1],*[round((float(s[k])-float(a["head"].get(z,0)))*.254,2) for k,z in zip([2,3,4,5,9,13],'xyzzzz')],s[11],s[14][:40])
