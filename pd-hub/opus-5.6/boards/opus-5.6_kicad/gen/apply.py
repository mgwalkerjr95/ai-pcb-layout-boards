"""Adds routes.json (and routed.json from the autorouter) to the placed board, fills zones, saves."""
import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import pcbnew
from mkboard import mm,V,dump
T=os.environ['TMPDIR']
def build(extra=None,fill=True,out=None):
    b=pcbnew.LoadBoard(T+'/p.kicad_pcb'); R=json.load(open(H+'/routes.json')); nb=b.GetNetsByName()
    PR=json.load(open(H+'/prune.json')) if extra and os.path.exists(H+'/prune.json') else []   # vias found to be connected on one layer only
    PT=json.load(open(H+'/prune_t.json')) if PR and os.path.exists(H+'/prune_t.json') else []
    at=lambda x,y,Q:any(abs(x-a)<.006 and abs(y-c)<.006 for a,c in Q)
    for src in [R]+([json.load(open(extra))] if extra else []):
        for x1,y1,x2,y2,w,l,n in src['tracks']:
            if (at(x1,y1,PT) or at(x2,y2,PT)) and abs(x1-x2)+abs(y1-y2)<.08: continue
            if (at(x1,y1,PT) or at(x2,y2,PT)) and (at(x1,y1,PR) or at(x2,y2,PR)): continue
            t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(mm(w)); t.SetLayer(b.GetLayerID(l)); t.SetNet(nb[n]); b.Add(t)
            if src is R: t.SetLocked(True)
        for x,y,d,h,n in src['vias']:
            if any(abs(x-a)<.006 and abs(y-c)<.006 for a,c in PR): continue
            v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetNet(nb[n]); b.Add(v)
            if src is R: v.SetLocked(True)
    for n,l,pr,pts in R['zones']:
        z=pcbnew.ZONE(b); z.SetLayer(b.GetLayerID(l)); z.SetNet(nb[n]); z.SetAssignedPriority(pr); z.SetLocalClearance(mm(.25 if pr==0 and l in('F.Cu','B.Cu') else .2)); z.SetMinThickness(mm(.2 if pr else .15))
        o=z.Outline(); o.NewOutline()
        for x,y in pts: o.Append(mm(x),mm(y))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if pr or l!='F.Cu' and 0 else pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(.2)); z.SetThermalReliefSpokeWidth(mm(.3))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName(f'{n} {l}'); b.Add(z)
    for x in(14.5,41.0,51.2):       # keep-out under the USB-C shells, from the Amphenol drawing
        z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(False); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetLayer(pcbnew.F_Cu); z.SetZoneName('USB-C shell keep-out')
        o=z.Outline(); o.NewOutline(); y1,y2=(0,6.80) if x<50 else (73.20,80)
        for p in((x-3.75,y1),(x+3.75,y1),(x+3.75,y2),(x-3.75,y2)): o.Append(mm(p[0]),mm(p[1]))
        b.Add(z)
    if fill: pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    out=out or H+'/../hub/usb_pd_hub.kicad_pcb'; pcbnew.SaveBoard(out,b,True); return b
if __name__=='__main__':
    ex=H+'/routed.json'; b=build(ex if os.path.exists(ex) and 'noauto' not in sys.argv else None); dump(b,T+'/b.json')
    if 'noauto' in sys.argv: dump(b,T+'/b0.json')
