import json,sys,glob,os,sexpdata as s
F=os.environ['F']
def see(x):
 if os.path.isfile(x+'.json'):
  a=json.load(open(x+'.json'))['result']['packageDetail']['dataStr']
  for p in a['shape']:
   if p.startswith('PAD~'):
    b=p.split('~'); print(b[8],b[1],*[round(float(k)*.254,3) for k in [float(b[2])-float(a['head']['x']),float(b[3])-float(a['head']['y']),b[4],b[5]]],b[11])
 else:
  q=glob.glob(F+'/*/'+x+'*.kicad_mod')[0]; print(q)
  for p in s.loads(open(q).read())[1:]:
   if type(p)==list and str(p[0])=='pad':print(p[1],*[s.dumps(k) for k in p[4:] if str(k[0]) in ('at','size','drill')])
if __name__=='__main__':
 for x in sys.argv[1:]:print(x);see(x)
