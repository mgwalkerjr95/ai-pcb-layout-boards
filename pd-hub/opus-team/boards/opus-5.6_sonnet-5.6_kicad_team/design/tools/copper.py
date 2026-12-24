"""Copper API for design/routes/*.py (KiCad python). All coordinates board-local mm, origin top-left, y down.
Route modules define  def route(c):  and use:
  c.pad("U301","7")            -> (x,y) of that pad (list index i for repeated numbers: c.pad("J501","SH",2)); c.pads(ref) -> {num:[(x,y,w,h,net),..]}
  c.net("VPD1")                -> full KiCad net name; local nets: c.net("buckboost1/SW1") == "/buckboost1/SW1"; any call below accepts the short form
  c.track(net,[(x,y),...],w,layer="F")        layers: "F","L2","L3","B"
  c.via(net,x,y,d=0.45,h=0.2)                 power/stitch vias: d=0.6,h=0.3
  c.vias(net,[(x,y),...],d,h)
  c.zone(net,layers,poly,prio=1,clear=0.2,minw=0.2,solid=True,name="")   solid=True: no thermal relief (power); False: thermal spokes
  c.keepout(layers,poly,tracks=True,vias=True,pour=True)
GND zones on all four layers over the whole board (priority 0) are made by the lead: do not draw them, just drop GND vias."""
import pcbnew,json
from build_board import V,mm,OX,OY,W,H
LAY={"F":pcbnew.F_Cu,"L2":pcbnew.In1_Cu,"L3":pcbnew.In2_Cu,"B":pcbnew.B_Cu}
class Copper:
    def __init__(c,b,owner=""):
        c.b=b; c.owner=owner; c.names={}; c.count=dict(track=0,via=0,zone=0)
        for n in b.GetNetInfo().NetsByName(): 
            s=str(n); c.names[s]=s
            if s.startswith("/"): c.names[s[1:]]=s
        c.fp={f.GetReference():f for f in b.GetFootprints()}
    def net(c,n):
        if n in c.names: return c.names[n]
        raise KeyError("no net "+n)
    def _n(c,n): return c.b.FindNet(c.net(n))
    def pads(c,ref):
        o={}
        for p in c.fp[ref].Pads():
            q=p.GetPosition(); s=p.GetBoundingBox(); o.setdefault(p.GetNumber(),[]).append((round(q.x/1e6-OX,4),round(q.y/1e6-OY,4),round(s.GetWidth()/1e6,3),round(s.GetHeight()/1e6,3),p.GetNetname()))
        return o
    def pad(c,ref,num,i=0): return c.pads(ref)[str(num)][i][:2]
    def track(c,net,pts,w=0.2,layer="F"):
        for a,b in zip(pts,pts[1:]):
            if abs(a[0]-b[0])+abs(a[1]-b[1])<1e-6: continue
            t=pcbnew.PCB_TRACK(c.b); t.SetStart(V(*a)); t.SetEnd(V(*b)); t.SetWidth(mm(w)); t.SetLayer(LAY[layer]); t.SetNet(c._n(net)); c.b.Add(t); c.count["track"]+=1
    def arc(c,net,s,m,e,w,layer="F"):
        t=pcbnew.PCB_ARC(c.b); t.SetStart(V(*s)); t.SetMid(V(*m)); t.SetEnd(V(*e)); t.SetWidth(mm(w)); t.SetLayer(LAY[layer]); t.SetNet(c._n(net)); c.b.Add(t)
    def via(c,net,x,y,d=0.45,h=0.2):
        v=pcbnew.PCB_VIA(c.b); v.SetPosition(V(x,y)); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(c._n(net)); c.b.Add(v); c.count["via"]+=1
    def vias(c,net,pts,d=0.6,h=0.3):
        for x,y in pts: c.via(net,x,y,d,h)
    def zone(c,net,layers,poly,prio=1,clear=0.2,minw=0.2,solid=True,name="",island=True):
        z=pcbnew.ZONE(c.b); ls=pcbnew.LSET()
        for l in ([layers] if isinstance(layers,str) else layers): ls.AddLayer(LAY[l])
        z.SetLayerSet(ls); z.SetNet(c._n(net)); o=z.Outline(); o.NewOutline()
        for x,y in poly: o.Append(V(x,y))
        z.SetAssignedPriority(prio); z.SetLocalClearance(mm(clear)); z.SetMinThickness(mm(minw)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(mm(0.2)); z.SetThermalReliefSpokeWidth(mm(0.25)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetZoneName(name or f"{c.owner}:{net}"); c.b.Add(z); c.count["zone"]+=1; return z
    def keepout(c,layers,poly,tracks=True,vias=True,pour=True):
        z=pcbnew.ZONE(c.b); ls=pcbnew.LSET()
        for l in ([layers] if isinstance(layers,str) else layers): ls.AddLayer(LAY[l])
        z.SetLayerSet(ls); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(vias); z.SetDoNotAllowZoneFills(pour); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        o=z.Outline(); o.NewOutline()
        for x,y in poly: o.Append(V(x,y))
        c.b.Add(z)
