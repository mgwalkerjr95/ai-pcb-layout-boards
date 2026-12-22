"""Creates the board with footprints, nets, outline, holes. Run with KiCad's python."""
import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import pcbnew, net, place
FP='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'; HUB=H+'/../hub'
mm=lambda v:int(round(v*1e6)); V=lambda x,y: pcbnew.VECTOR2I(mm(x),mm(y))
def make(fresh=True):
    comps,nets=net.load(fresh)
    b=pcbnew.CreateEmptyBoard(); b.SetCopperLayerCount(4)
    ni={}
    for n in nets:
        o=pcbnew.NETINFO_ITEM(b,n); b.Add(o); ni[n]=o
    pn={(r,p):n for n,v in nets.items() for r,p in v}
    for r,c in comps.items():
        l,n=c['fp'].split(':')
        f=pcbnew.FootprintLoad(HUB+'/hub.pretty' if l=='hub' else FP+l+'.pretty',n)
        f.SetFPID(pcbnew.LIB_ID(l,n)); f.SetReference(r); f.SetValue(c['value']); f.SetPath(pcbnew.KIID_PATH(c['path']))
        f.SetSheetname(c['sheet'])
        for k,v in c['fields'].items():
            if k in('Footprint','Datasheet','Description'): continue
            f.SetField(k,v)
            for q in f.GetFields():
                if q.GetName()==k: q.SetVisible(False); q.SetLayer(pcbnew.F_Fab)
        x,y,a=place.PL[r]; b.Add(f); f.SetPosition(V(x,y)); f.SetOrientationDegrees(a)
        for p in f.Pads():
            k=(r,p.GetNumber())
            if k in pn: p.SetNet(ni[pn[k]])
    def line(a,c,ly,w):
        s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(ly); s.SetWidth(mm(w)); b.Add(s)
    r=2.0; E=pcbnew.Edge_Cuts
    line((r,0),(100-r,0),E,.1); line((100,r),(100,80-r),E,.1); line((100-r,80),(r,80),E,.1); line((0,80-r),(0,r),E,.1)
    import math
    for cx,cy,a0 in((r,r,180),(100-r,r,270),(100-r,80-r,0),(r,80-r,90)):
        s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); q=lambda a:V(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a)))
        s.SetArcGeometry(q(a0),q(a0+45),q(a0+90)); s.SetLayer(E); s.SetWidth(mm(.1)); b.Add(s)
    for i,(x,y) in enumerate(place.HOLES,1):
        f=pcbnew.FootprintLoad(HUB+'/hub.pretty','MountingHole_3.2mm_M3'); f.SetFPID(pcbnew.LIB_ID('hub','MountingHole_3.2mm_M3')); f.SetReference(f'H{i}'); f.SetValue('M3'); b.Add(f); f.SetPosition(V(x,y))
        f.SetAttributes(pcbnew.FP_EXCLUDE_FROM_POS_FILES|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_BOARD_ONLY); f.Reference().SetVisible(False); f.Value().SetVisible(False)
    return b,ni
def dump(b,fn):
    d=dict(pads=[],crt={},tracks=[],vias=[],npth=[],zones=[])
    for f in b.GetFootprints():
        r=f.GetReference(); c=f.GetCourtyard(pcbnew.F_CrtYd); 
        d['crt'][r]=[[(c.Outline(i).CPoint(j).x/1e6,c.Outline(i).CPoint(j).y/1e6) for j in range(c.Outline(i).PointCount())] for i in range(c.OutlineCount())]
        for p in f.Pads():
            s=pcbnew.SHAPE_POLY_SET(); 
            for ly in ('F.Cu','B.Cu'):
                li=b.GetLayerID(ly)
                if not p.IsOnLayer(li): continue
                s=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s,li,0,5000,pcbnew.ERROR_OUTSIDE)
                o=s.Outline(0); d['pads'].append(dict(r=r,n=p.GetNumber(),net=p.GetNetname(),l=ly,p=[(o.CPoint(j).x/1e6,o.CPoint(j).y/1e6) for j in range(o.PointCount())],c=(p.GetPosition().x/1e6,p.GetPosition().y/1e6),h=(p.GetDrillSize().x/1e6,p.GetDrillSize().y/1e6),t=p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH))
            if p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH: d['npth'].append((p.GetPosition().x/1e6,p.GetPosition().y/1e6,p.GetDrillSize().x/1e6,p.GetDrillSize().y/1e6))
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA': d['vias'].append((t.GetPosition().x/1e6,t.GetPosition().y/1e6,t.GetWidth(pcbnew.F_Cu)/1e6,t.GetDrill()/1e6,t.GetNetname()))
        else: d['tracks'].append((t.GetStart().x/1e6,t.GetStart().y/1e6,t.GetEnd().x/1e6,t.GetEnd().y/1e6,t.GetWidth()/1e6,t.GetLayerName(),t.GetNetname()))
    for z in b.Zones():
        for ly in z.GetLayerSet().Seq():
            ps=z.GetFilledPolysList(ly)
            for i in range(ps.OutlineCount()):
                o=ps.Outline(i); d['zones'].append(dict(l=b.GetLayerName(ly),net=z.GetNetname(),p=[(o.CPoint(j).x/1e6,o.CPoint(j).y/1e6) for j in range(o.PointCount())],h=[[(ps.Hole(i,k).CPoint(j).x/1e6,ps.Hole(i,k).CPoint(j).y/1e6) for j in range(ps.Hole(i,k).PointCount())] for k in range(ps.HoleCount(i))]))
    json.dump(d,open(fn,'w'))
if __name__=='__main__':
    fresh='-n' not in sys.argv
    b,_=make(fresh); ct={f.GetReference():(lambda c:(c.GetLeft()/1e6,c.GetTop()/1e6,c.GetRight()/1e6,c.GetBottom()/1e6))(f.GetCourtyard(pcbnew.F_CrtYd).BBox()) for f in b.GetFootprints()}
    json.dump(dict(fps={r:c['fp'].split(':')[1] for r,c in net.load(False)[0].items()},courts=ct),open(os.environ['TMPDIR']+'/fp.json','w'))
    import subprocess; print(subprocess.run([H+'/../.venv/bin/python','-c','import sys,json,os; sys.path.insert(0,%r); import place; d=json.load(open(os.environ["TMPDIR"]+"/fp.json")); print(place.legalise(d["fps"],d["courts"])); json.dump(place.PL,open(%r,"w"))'%(H,H+'/placed.json')],capture_output=True,text=True))
    place.PL=json.load(open(H+'/placed.json')); b,_=make(False)
    pcbnew.SaveBoard(os.environ['TMPDIR']+'/p.kicad_pcb',b); dump(b,os.environ['TMPDIR']+'/b.json')
