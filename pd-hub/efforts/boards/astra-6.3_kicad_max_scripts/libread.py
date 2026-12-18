import sys;sys.path.insert(0,"work/lib")
import glob,sexpdata as s
def get(o,t):return next((x[1:] for x in o if type(x)==list and str(x[0])==t),[])
def libpads(q):
 f=glob.glob('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/*pretty/'+q+'*.kicad_mod')[0]
 return s.loads(open(f).read())
if __name__=='__main__':
 import sys
 for q in sys.argv[1:]:
  a=libpads(q); print(a[1],get(a,'descr'))
  for p in a:
   if type(p)==list and str(p[0])=='pad': print(p[1],*get(p,'at'),*get(p,'size'),*get(p,'drill'))
   if type(p)==list and str(p[0])=='fp_text' and 'edge' in str(p).lower():print(p[2],get(p,'at'))
