"""Last board step: silkscreen, centre the board on the sheet, origins, title block."""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import pcbnew,silk
from mkboard import V
fn=H+'/../hub/usb_pd_hub.kicad_pcb'; b=pcbnew.LoadBoard(fn); json.dump(silk.run(b),open(H+'/hidden_refs.json','w'))
off=V(50,50)
for L in(list(b.GetFootprints()),list(b.GetTracks()),list(b.Zones()),list(b.GetDrawings())):
    for o in L: o.Move(off)
ds=b.GetDesignSettings(); ds.SetAuxOrigin(V(50,130)); ds.SetGridOrigin(V(50,130))
t=b.GetTitleBlock(); t.SetTitle('USB-C PD hub'); t.SetRevision('A'); t.SetDate('2026-12-21'); t.SetComment(0,'100 x 80 mm, 4 layers, JLC04161H-7628'); b.SetTitleBlock(t)
pcbnew.SaveBoard(fn,b,True)
