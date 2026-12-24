#!/usr/bin/env python3
"""KiCad python. assemble.py [--only owner,owner] [--out file] [--gnd] [--drc] [--box x1 y1 x2 y2]
Placement + design/routes/<owner>.py copper -> filled board; optional DRC summary (kicad-cli) limited to a box."""
import sys,os,json,subprocess,importlib.util,glob
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); sys.path[:0]=[HERE,ROOT+"/design/routes"]
import pcbnew,build_board as BB; from copper import Copper,LAY
from pairs import Pairs
ORDER=["data","power","pd","lead","auto","finish"]
def arg(n,d=None): return sys.argv[sys.argv.index(n)+1] if n in sys.argv else d
def gnd(b,c):
    E=0.4; poly=[(E,E),(BB.W-E,E),(BB.W-E,BB.H-E),(E,BB.H-E)]
    for l in ("F","L2","L3","B"): c.zone("GND",l,poly,prio=0,clear=0.2 if l!="L2" else 0.2,minw=0.2,solid=False,name="GND "+l)
def side(f):
    p=f.replace(".kicad_pcb",".kicad_pro")
    if os.path.abspath(os.path.dirname(f))!=ROOT+"/hw":
        import shutil; shutil.copy(ROOT+"/hw/usbpd_hub.kicad_pro",p); d=os.path.dirname(f)
        for t in ("sym-lib-table","fp-lib-table"): open(d+"/"+t,"w").write(open(ROOT+"/hw/"+t).read().replace("${KIPRJMOD}/lib",ROOT+"/hw/lib"))
        dru=ROOT+"/hw/usbpd_hub.kicad_dru"
        if os.path.exists(dru): shutil.copy(dru,f.replace(".kicad_pcb",".kicad_dru"))
def drc(f,box):
    j=f.replace(".kicad_pcb",".drc.json")
    r=subprocess.run(["kicad-cli","pcb","drc","--format","json","--severity-all","--all-track-errors","-o",j,f],capture_output=True,text=True)
    D=json.load(open(j)); C={}
    for v in D["violations"]:
        it=[(i["description"],round(i["pos"]["x"]-BB.OX,2),round(i["pos"]["y"]-BB.OY,2)) for i in v["items"]]
        if box and not any(box[0]<=i[1]<=box[2] and box[1]<=i[2]<=box[3] for i in it): continue
        C.setdefault((v["severity"],v["type"]),[]).append((v["description"],it))
    un=0; ul=[]
    for v in D["unconnected_items"]:
        it=[(i["description"],round(i["pos"]["x"]-BB.OX,2),round(i["pos"]["y"]-BB.OY,2)) for i in v["items"]]
        if box and not all(box[0]<=i[1]<=box[2] and box[1]<=i[2]<=box[3] for i in it): continue
        un+=1; ul.append(it)
    n=int(arg("--max","6"))
    for k,v in sorted(C.items()):
        print("DRC",*k,len(v))
        if k[1] in ("silk_over_copper","silk_overlap","silk_edge_clearance","lib_footprint_mismatch","lib_footprint_issues","text_height","text_thickness") and "--silk" not in sys.argv: continue
        for d,it in v[:n]: print("    ",d[:110],"|"," / ".join(f"{a[:60]} ({x},{y})" for a,x,y in it))
    print("unconnected",un)
    if "--un" in sys.argv:
        for it in ul: print("   ~"," / ".join(f"{a[:55]} ({x},{y})" for a,x,y in it))
def main():
    place=json.load(open(ROOT+"/design/placement.json")); only=arg("--only"); out=os.path.abspath(arg("--out",ROOT+"/work/board.kicad_pcb")); os.makedirs(os.path.dirname(out),exist_ok=True)
    b=BB.build(place,out); mods=only.split(",") if only else ORDER
    for m in mods:
        p=f"{ROOT}/design/routes/{m}.py"
        if not os.path.exists(p): continue
        sp=importlib.util.spec_from_file_location("route_"+m,p); M=importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
        c=Pairs(b,m); M.route(c); print(m,c.count); [print("  pair %-14s %-2s len %.2f skew %+.3f"%r) for r in c.report]
    if "--nognd" not in sys.argv: gnd(b,Copper(b,"gnd"))
    for f in b.GetFootprints(): # ICs: exposed pads, their thermal vias and ground pins join the pours without thermal spokes
        if f.GetReference()[0]=="U":
            for p in f.Pads():
                if p.GetNetname()=="GND": p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    want={t.m_Uuid.AsString():t.GetNetname() for t in b.GetTracks()}; pn={(f.GetReference(),p.GetNumber(),p.GetPosition().x,p.GetPosition().y):p.GetNetname() for f in b.GetFootprints() for p in f.Pads()}
    side(out); pcbnew.SaveBoard(out,b); side(out)
    b=pcbnew.LoadBoard(out); b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(out,b); side(out); print("saved",out)
    if "--prune" in sys.argv: # hand-off vias and stubs nobody used
        for k in range(4):
            j=out.replace(".kicad_pcb",".prune.json"); subprocess.run(["kicad-cli","pcb","drc","--format","json","--severity-all","-o",j,out],capture_output=True)
            ids={i["uuid"] for v in json.load(open(j))["violations"] if v["type"] in("via_dangling","track_dangling") for i in v["items"]}
            b=pcbnew.LoadBoard(out); dead=[t for t in b.GetTracks() if t.m_Uuid.AsString() in ids]
            print("prune pass",k,len(dead),"dangling items removed")
            if not dead: break
            for t in dead: b.Delete(t)
            b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(out,b); side(out)
    bad=0
    for t in pcbnew.LoadBoard(out).GetTracks():
        w=want.get(t.m_Uuid.AsString())
        if w is not None and w!=t.GetNetname():
            bad+=1; q=t.GetPosition(); print(f"NET CHANGED: {t.GetClass()} drawn as {w} became {t.GetNetname()} at ({q.x/1e6-BB.OX:.2f},{q.y/1e6-BB.OY:.2f})")
    print("net integrity:",len(want),"tracks/vias,",bad,"changed")   # reload: the filler needs the project's DRC engine
    if "--drc" in sys.argv:
        bx=None
        if "--box" in sys.argv: i=sys.argv.index("--box"); bx=[float(v) for v in sys.argv[i+1:i+5]]
        drc(out,bx)
if __name__=="__main__": main()
