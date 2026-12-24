#!/usr/bin/env python3
"""KiCad-python: create hw/usbpd_hub.kicad_pcb from work/netlist.xml + design/placement.json (board-local mm, origin top-left corner).
Placement only; copper is added by route_*.py / zones.py."""
import pcbnew,json,os,sys,xml.etree.ElementTree as ET
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OX,OY,W,H=50.0,50.0,100.0,80.0
FPD="/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
mm=pcbnew.FromMM
def V(x,y): return pcbnew.VECTOR2I(mm(x+OX),mm(y+OY))
def load_fp(fpid):
    l,n=fpid.split(":"); d=f"{ROOT}/hw/lib/{l}.pretty"
    if not os.path.isdir(d): d=f"{FPD}/{l}.pretty"
    f=pcbnew.FootprintLoad(d,n)
    if f is None: raise SystemExit("footprint missing "+fpid)
    f.SetFPID(pcbnew.LIB_ID(l,n)); return f
def rules(b):
    b.SetCopperLayerCount(4); ds=b.GetDesignSettings()
    ds.SetBoardThickness(mm(1.6))
    ds.m_MinClearance=mm(0.1); ds.m_TrackMinWidth=mm(0.127); ds.m_ViasMinSize=mm(0.4); ds.m_MinThroughDrill=mm(0.2); ds.m_ViasMinAnnularWidth=mm(0.1)
    ds.m_HoleClearance=mm(0.2); ds.m_HoleToHoleMin=mm(0.25); ds.m_CopperEdgeClearance=mm(0.3)
    ds.m_SolderMaskExpansion=mm(0.0) if hasattr(ds,"m_SolderMaskExpansion") else 0; ds.m_SolderMaskMinWidth=0
    ds.m_MinSilkTextHeight=mm(0.8); ds.m_MinSilkTextThickness=mm(0.12)
def line(b,x1,y1,x2,y2,layer,w):
    s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(x1,y1)); s.SetEnd(V(x2,y2)); s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
def text(b,t,x,y,h=1.0,layer=pcbnew.F_SilkS,rot=0,bold=False,just=None):
    q=pcbnew.PCB_TEXT(b); q.SetText(t); q.SetPosition(V(x,y)); q.SetLayer(layer); q.SetTextSize(pcbnew.VECTOR2I(mm(h),mm(h))); q.SetTextThickness(mm(max(0.15,h*0.15 if not bold else h*.2))); q.SetTextAngleDegrees(rot)
    if just: q.SetHorizJustify(just)
    if layer==pcbnew.B_SilkS: q.SetMirrored(True)
    b.Add(q); return q
def arc_outline(b,r=2.0):
    L=pcbnew.Edge_Cuts
    for a in((r,0,W-r,0),(W,r,W,H-r),(W-r,H,r,H),(0,H-r,0,r)): line(b,*a,L,0.1)
    import math
    k=r*(1-math.sqrt(.5))
    for s,m,e in(((0,r),(k,k),(r,0)),((W-r,0),(W-k,k),(W,r)),((W,H-r),(W-k,H-k),(W-r,H)),((r,H),(k,H-k),(0,H-r))):
        q=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_ARC); q.SetArcGeometry(V(*s),V(*m),V(*e)); q.SetLayer(L); q.SetWidth(mm(0.1)); b.Add(q)
def build(place,out):
    b=pcbnew.NewBoard(out); rules(b); arc_outline(b)
    t=ET.parse(ROOT+"/work/netlist.xml").getroot(); nets={}; pins={}
    for n in t.find("nets"):
        ni=pcbnew.NETINFO_ITEM(b,n.get("name")); b.Add(ni); nets[n.get("name")]=ni
        for q in n: pins[(q.get("ref"),q.get("pin"))]=n.get("name")
    nop=[]; park=[2.0,-49.0]
    for c in t.find("components"):
        ref=c.get("ref"); f=load_fp(c.find("footprint").text); f.SetReference(ref); f.SetValue(c.find("value").text)
        sp=c.find("sheetpath"); ts=c.find("tstamps").text.split()[0]
        f.SetPath(pcbnew.KIID_PATH(sp.get("tstamps")+ts)); f.SetSheetname(sp.get("names")); 
        for p in c.findall("property"):
            if p.get("name")=="Sheetfile": f.SetSheetfile(p.get("value"))
        fl=c.find("fields")
        if fl is not None:
            for q in fl:
                n=q.get("name")
                if n in("LCSC","MPN","Manufacturer") and q.text: f.SetField(n,q.text); f.GetField(n).SetVisible(False)
                if n in ("Datasheet","Description") and q.text:
                    try: f.SetField(n,q.text); f.GetField(n).SetVisible(False)
                    except Exception: pass
        names={p.get("name") for p in c.findall("property")}
        at=f.GetAttributes()
        if "dnp" in names: at|=pcbnew.FP_DNP
        if "exclude_from_bom" in names: at|=pcbnew.FP_EXCLUDE_FROM_BOM
        f.SetAttributes(at)
        b.Add(f)
        f.Value().SetVisible(False)
        for p in f.Pads():
            nm=pins.get((ref,p.GetNumber()))
            if nm: p.SetNet(nets[nm])
        if ref in place:
            x,y,r=place[ref][:3]; f.SetPosition(V(x,y))
            if len(place[ref])>3 and place[ref][3]=="B": f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
            f.SetOrientationDegrees(r)
        else:
            nop.append(ref); f.SetPosition(V(*park)); park[0]+=6
            if park[0]>140: park=[2.0,park[1]+8]
    k=0
    for x,y in((4,4),(W-4,4),(4,H-4),(W-4,H-4)):
        k+=1; f=load_fp("MountingHole:MountingHole_3.2mm_M3_ISO7380_Pad" if False else "MountingHole:MountingHole_3.2mm_M3"); f.SetReference(f"H{k}"); f.SetPosition(V(x,y)); f.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES|pcbnew.FP_BOARD_ONLY)
        f.Reference().SetVisible(False); f.Value().SetVisible(False); b.Add(f)
    if nop: print("unplaced",len(nop),nop)
    b.BuildConnectivity(); return b
if __name__=="__main__":
    place=json.load(open(ROOT+"/design/placement.json")) if os.path.exists(ROOT+"/design/placement.json") else {}
    b=build(place,ROOT+"/work/placed.kicad_pcb"); pcbnew.SaveBoard(ROOT+"/work/placed.kicad_pcb",b); print("ok",len(b.GetFootprints()))
