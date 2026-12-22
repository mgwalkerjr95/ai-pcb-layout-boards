import subprocess,sys,os,re
import numpy as np
T=os.environ['TMPDIR']
for r in sys.argv[1:]:
    f=f'{T}/{r}.stl'; q=subprocess.run(['kicad-cli','pcb','export','stl','--no-board-body','--subst-models','--component-filter',r,'--user-origin','50x50mm','-f','-o',f,'../hub/usb_pd_hub.kicad_pcb'],capture_output=True,text=True)
    b=open(f,'rb').read(); n=int.from_bytes(b[80:84],'little') if not b[:5]==b'solid' or b[84-4:84] else 0
    if b[:5]==b'solid': V=np.array(re.findall(rb'vertex\s+(\S+)\s+(\S+)\s+(\S+)',b),float)
    else: V=np.frombuffer(b[84:],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]),count=n)['v'].reshape(-1,3)
    V=V*(1,-1,1); print(r,len(V),'min',V.min(0).round(2),'max',V.max(0).round(2))
    for z0,z1 in((-9,-.8),(-.3,.05),(.05,.4),(2,20)):
        k=(V[:,2]>z0)&(V[:,2]<z1)
        if k.any(): print('   z',z0,z1,'x',V[k,0].min().round(2),V[k,0].max().round(2),'y',V[k,1].min().round(2),V[k,1].max().round(2))
