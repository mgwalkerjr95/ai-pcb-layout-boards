import pcbnew,json,os
b=pcbnew.LoadBoard('../hub/usb_pd_hub.kicad_pcb'); m=1e6; o={}
for f in b.GetFootprints():
    p=f.GetPosition(); o[f.GetReference()]=dict(x=p.x/m,y=p.y/m,r=f.GetOrientationDegrees(),side='T' if f.GetLayer()==pcbnew.F_Cu else 'B',
      pads=[(q.GetNumber(),q.GetPosition().x/m,q.GetPosition().y/m) for q in f.Pads() if q.GetNumber()],attr=f.GetAttributes())
json.dump(o,open(os.environ['TMPDIR']+'/fps.json','w')); print(len(o))
