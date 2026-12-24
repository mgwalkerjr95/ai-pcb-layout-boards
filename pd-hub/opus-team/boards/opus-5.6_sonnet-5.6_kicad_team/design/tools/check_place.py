"""KiCad python: courtyard overlaps / outside board / SVG->PNG preview of work/placed.kicad_pcb"""
import pcbnew,sys,os,subprocess
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
f=sys.argv[1] if len(sys.argv)>1 else ROOT+"/work/placed.kicad_pcb"
b=pcbnew.LoadBoard(f); m=pcbnew.ToMM
L=[]
for fp in b.GetFootprints():
    p=fp.GetPosition()
    if m(p.y)<20: continue
    s=pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    c=fp.GetCourtyard(s)
    if c.OutlineCount()==0: print("no courtyard",fp.GetReference()); continue
    L.append((fp.GetReference(),c,c.BBox(),fp.IsFlipped()))
n=0
for i,(r,c,bb,fl) in enumerate(L):
    if (m(bb.GetLeft())<50.2 or m(bb.GetRight())>149.8 or m(bb.GetTop())<50.2 or m(bb.GetBottom())>129.8): print("EDGE",r,*(round(v-50,2) for v in(m(bb.GetLeft()),m(bb.GetTop()),m(bb.GetRight()),m(bb.GetBottom()))))
    for r2,c2,b2,f2 in L[i+1:]:
        if fl==f2 and bb.Intersects(b2):
            x=pcbnew.SHAPE_POLY_SET(c); x.BooleanIntersection(c2)
            if x.Area()>1e6: n+=1; q=x.BBox(); print("OVERLAP",r,r2,"%.2f x %.2f at (%.1f,%.1f)"%(m(q.GetWidth()),m(q.GetHeight()),m(q.GetCenter().x)-50,m(q.GetCenter().y)-50))
print("overlaps",n)
