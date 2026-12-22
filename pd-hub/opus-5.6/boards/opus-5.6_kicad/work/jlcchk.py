# jlcchk.py  measure the finished board against JLCPCB's published multilayer limits
import pcbnew,sys,collections
b=pcbnew.LoadBoard('../hub/usb_pd_hub.kicad_pcb'); m=1e6; F=pcbnew
pads=[p for f in b.GetFootprints() for p in f.Pads()]
pr=lambda p:(p.GetParentFootprint().GetReference()+'.'+p.GetNumber(),p.GetNetname())
seen=set()
for p in pads:
    d=p.GetDrillSize()
    if d.x==0: continue
    s=p.GetSize(); k=(p.GetAttribute(),d.x,d.y,s.x,s.y,p.GetParentFootprint().GetFPID().GetLibItemName().c_str() if hasattr(p.GetParentFootprint().GetFPID().GetLibItemName(),'c_str') else str(p.GetParentFootprint().GetFPID().GetLibItemName()))
    if k in seen: continue
    seen.add(k); w,l=sorted((d.x/m,d.y/m)); print('NPTH' if p.GetAttribute()==F.PAD_ATTRIB_NPTH else 'PTH',pr(p)[0],k[5],'drill',w,l,'ratio',round(l/w,2),'ring',round(min(s.x-d.x,s.y-d.y)/2/m,3))
CU=[(F.F_Cu,'F'),(F.In1_Cu,'In1'),(F.In2_Cu,'In2'),(F.B_Cu,'B')]
trk=list(b.GetTracks()); zs=[z for z in b.Zones() if not z.GetIsRuleArea()]
res=collections.defaultdict(list)
for p in pads:
    d=p.GetDrillSize()
    if d.x==0: continue
    np=p.GetAttribute()==F.PAD_ATTRIB_NPTH; hs=p.GetEffectiveHoleShape(); lim=0.2 if np else 0.28; bb=p.GetBoundingBox(); bb.Inflate(int(1e6))
    for l,ln in CU:
        L=lim if np or ln in 'FB' else 0.3
        def test(it,nm,net):
            if not np and net==p.GetNetname(): return
            lo=0; 
            if it.Collide(hs,int(L*m)-1000):
                g=next(x/100 for x in range(0,40) if it.Collide(hs,int(x/100*m)+1000)); res[('NPTH' if np else 'PTH')+' hole to copper < %.2f'%L].append((pr(p)[0],ln,nm,net,g))
        for t in trk:
            if t.IsOnLayer(l) and t.GetBoundingBox().Intersects(bb): test(t.GetEffectiveShape(l),t.GetClass(),t.GetNetname())
        for z in zs:
            if z.IsOnLayer(l) and z.GetBoundingBox().Intersects(bb) and z.HasFilledPolysForLayer(l): test(z.GetFilledPolysList(l),'zone',z.GetNetname())
        for q in pads:
            if q is not p and q.IsOnLayer(l) and q.GetBoundingBox().Intersects(bb) and pr(q)!=pr(p): test(q.GetEffectiveShape(l),'pad '+pr(q)[0],q.GetNetname())
# smd pad to pad, different nets
sm=[p for p in pads if p.IsOnLayer(F.F_Cu)]
for i,p in enumerate(sm):
    bb=p.GetBoundingBox(); bb.Inflate(150000); s=p.GetEffectiveShape(F.F_Cu)
    for q in sm[i+1:]:
        if q.GetNetname()==p.GetNetname() and p.GetNetname(): continue
        if bb.Intersects(q.GetBoundingBox()) and s.Collide(q.GetEffectiveShape(F.F_Cu),149000): res['pad to pad <0.15'].append((pr(p),pr(q)))
sz=collections.Counter()
for p in sm:
    if p.GetNumber(): sz[(round(min(p.GetSize().x,p.GetSize().y)/m,3),p.GetParentFootprint().GetValue())]+=1
print('narrow pads',sorted((k,v) for k,v in sz.items() if k[0]<.25))
ds=b.GetDesignSettings(); print('mask exp',ds.m_SolderMaskExpansion/m,'min web',ds.m_SolderMaskMinWidth/m)
for k,v in res.items():
    print('##',k,len(v)); 
    for x in sorted(set(v),key=lambda x:x[-1])[:14]: print('  ',x)
