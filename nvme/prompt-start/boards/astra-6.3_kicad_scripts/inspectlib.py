import sexpdata as s,glob
d='/Applications/KiCad/KiCad.app/Contents/SharedSupport/'
def many(f,t):return [i for i in f if type(i)==list and str(i[0])==t]
def one(f,t):return next(iter(many(f,t)),[None])
def get(n):return s.loads(open(glob.glob(d+'footprints/'+n+'*.kicad_mod')[0]).read())
if __name__=='__main__':
 for n in ['Connector_PCBEdge.pretty/TE_M.2_M','Connector_USB.pretty/USB_C_Receptacle_GCT_USB4115','Connector_USB.pretty/USB_C_Receptacle_Amphenol_12401548E4-2A','Connector_USB.pretty/USB_C_Receptacle_Molex_105450']:
  f=get(n);print(n,one(f,'descr'))
  for p in many(f,'pad'):
   if p[1] in ['1','2','75','67','74','MP','41','43','A1','A2','A3','A4','A5','A6','B1','B2','B3','B4','B5','B6','A12','B12','S1','']:print(p[1],str(p[2]),one(p,'at')[1:],one(p,'size')[1:],one(p,'drill')[1:])
  for p in many(f,'fp_line'):
   if 'User' in one(p,'layer')[1]:print(one(p,'start'),one(p,'end'))
