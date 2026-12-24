#!/usr/bin/env python3
"""Merge block placements into design/placement.json. FLOOR: block -> (x, y, rot, refmap)"""
import json,math,os,sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0,ROOT+"/design")
def rotp(x,y,r):       # KiCad: positive = CCW with y down
    a=math.radians(r); c,s=math.cos(a),math.sin(a); return x*c+y*s,-x*s+y*c
def main():
    import floor
    B={}
    for f in("power","data","pd"):
        p=f"{ROOT}/design/blocks/{f}_place.json"
        if os.path.exists(p): B.update(json.load(open(p)))
    out={}
    for blk,(x,y,r,rm) in floor.FLOOR.items():
        if blk.split("@")[0] not in B: print("no block",blk); continue
        for ref,v in B[blk.split("@")[0]].items():
            q=rm(ref) if rm else ref
            if q is None: continue
            dx,dy=rotp(v[0],v[1],r); out[q]=[round(x+dx,3),round(y+dy,3),(v[2]+r)%360]
    for ref,v in floor.OVERRIDE.items(): out[ref]=v
    for blk in B:
        if blk not in {k.split("@")[0] for k in floor.FLOOR}: print("block not placed:",blk)
    json.dump(out,open(ROOT+"/design/placement.json","w"),indent=0); print(len(out),"placed")
if __name__=="__main__": main()
