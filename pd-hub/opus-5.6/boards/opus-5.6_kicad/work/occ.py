import sys; sys.path.insert(0,'../gen')
import pcbnew,silk
src=open('../gen/silk.py').read().replace("    import labels\n","    global OCC; OCC=[bytearray(r) for r in occ]\n    import labels\n")
ns={'__name__':'x','__file__':silk.__file__}; exec(compile(src,'s','exec'),ns)
b=pcbnew.LoadBoard('../hub/usb_pd_hub.kicad_pcb'); 
f=b.FindFootprintByReference('D601')
for g in f.GraphicalItems(): q=g.GetBoundingBox(); print(g.GetClass(),g.GetLayerName(),[round(v/1e6,2) for v in(q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom())])
ns['run'](b)
for y in range(0,110,2): print('%.1f'%(y/20),''.join('#' if v else '.' for v in ns['OCC'][y][18*20:29*20:2]))
