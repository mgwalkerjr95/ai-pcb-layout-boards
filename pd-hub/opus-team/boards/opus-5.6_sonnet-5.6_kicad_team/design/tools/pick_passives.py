#!/usr/bin/env python3
"""Assign JLCPCB part numbers to plain R/C: base library first, else best stocked. Writes design/passives.json"""
import sys,os,re,json,urllib.request,concurrent.futures as cf
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); sys.path[:0]=[HERE]
import gen_sch
API="https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList/v2"
def q(kw,n=60):
    for t in range(3):
        try:
            r=urllib.request.Request(API,json.dumps({"keyword":kw,"currentPage":1,"pageSize":n}).encode(),{"Content-Type":"application/json","User-Agent":"Mozilla/5.0"})
            d=json.load(urllib.request.urlopen(r,timeout=30)); return ((d.get("data") or {}).get("componentPageInfo") or {}).get("list") or []
        except Exception as e: err=e
    print("query failed",kw,err); return []
M={"p":1e-12,"n":1e-9,"u":1e-6,"µ":1e-6,"μ":1e-6,"m":1e-3,"k":1e3,"K":1e3,"M":1e6,"R":1,"":1}
def num(s):
    s=s.strip(); m=re.fullmatch(r"([\d.]+)\s*([pnuµμmkKMR]?)(\d*)[FΩ]?",s)
    if not m: return None
    v=m[1]+("."+m[3] if m[3] else ""); return float(v)*M[m[2]]
def attrs(c):
    t=(c.get("describe") or "")+" "+(c.get("componentModelEn") or ""); a={}
    m=re.search(r"(?<![\w.])([\d.]+)([pnuµμ])F",t); a["C"]=float(m[1])*M[m[2]] if m else None
    m=re.search(r"(?<![\w.])([\d.]+)([mkKM]?)Ω",t); a["R"]=float(m[1])*M[m[2]] if m else None
    m=re.search(r"(?<![\w.])([\d.]+)(k?)V(?!\w)",t); a["V"]=float(m[1])*(1000 if m[2] else 1) if m else None
    m=re.search(r"±([\d.]+)%",t); a["T"]=float(m[1]) if m else None
    m=re.search(r"\b(X7R|X7S|X7T|X5R|X6S|C0G|NP0|Y5V|X8R)\b",t); a["D"]={"NP0":"C0G"}.get(m[1],m[1]) if m else None
    return a
OK={"X5R":{"X5R","X6S","X7R","X7S","X7T"},"X6S":{"X6S","X7R","X7S"},"X7R":{"X7R","X8R"},"X7S":{"X7S","X7R"},"X7T":{"X7T","X7S","X7R"},"C0G":{"C0G"},"NP0":{"C0G"}}
def pick(k):
    kind,val,pkg=k; f=val.replace(" ","/").split("/"); v=num(f[0]); 
    if v is None: return k,None,"cannot parse"
    cand={}
    if kind=="R":
        tol=next((float(x[:-1]) for x in f[1:] if x.endswith("%")),1.0); disp=("%g"%(v/1e6)+"MΩ" if v>=1e6 else "%g"%(v/1e3)+"kΩ" if v>=1e3 else "%g"%v+"Ω" if v>=1 or v==0 else "%g"%(v*1e3)+"mΩ")
        for kw in(f"{disp} {pkg} ±{tol:g}% resistor",f"{disp} {pkg}"):
            for c in q(kw): cand[c["componentCode"]]=c
        good=[c for c in cand.values() if c["componentSpecificationEn"]==pkg and (a:=attrs(c))["R"] is not None and abs(a["R"]-v)<=1e-6*max(v,1e-6) and (v==0 or a["T"] is not None and a["T"]<=tol)]
    else:
        volt=next((float(x[:-1]) for x in f[1:] if re.fullmatch(r"[\d.]+V",x)),0); di=next((x for x in f[1:] if x in OK),None)
        disp="%g"%(v*1e12)+"pF" if v<0.9999e-9 else "%g"%round(v*1e9,3)+"nF" if v<0.9999e-6 else "%g"%round(v*1e6,3)+"uF"
        for kw in(f"{disp} {pkg} {volt:g}V {di or ''}",f"{disp} {pkg}",f"{disp} {pkg} {di or ''}"):
            for c in q(kw): cand[c["componentCode"]]=c
        good=[c for c in cand.values() if c["componentSpecificationEn"]==pkg and (a:=attrs(c))["C"] is not None and abs(a["C"]-v)<1e-3*v and (a["V"] or 0)>=volt and (di is None or a["D"] in OK[di])]
    if not good: return k,None,f"no match among {len(cand)}"
    def score(c):
        a=attrs(c); return (c["componentLibraryType"]!="base",c["stockCount"]<20000,(a["V"] or 0) if kind=="C" and c["componentLibraryType"]!="base" and False else 0,(c["componentPrices"] or [{}])[0].get("productPrice",9))
    good=[c for c in good if c["stockCount"]>=1000] or good
    c=min(good,key=score); return k,dict(lcsc=c["componentCode"],mpn=c["componentModelEn"],mfr=c["componentBrandEn"],stock=c["stockCount"],lib=c["componentLibraryType"],price=(c["componentPrices"] or [{}])[0].get("productPrice"),desc=c.get("describe")),""
if __name__=="__main__":
    p=ROOT+"/design/passives.json"; old={} if "--all" in sys.argv or not os.path.exists(p) else json.load(open(p))
    ks={}
    for s in gen_sch.load():
        for q_ in s.parts:
            if q_["pkg"] and q_["sym"] in("Device:R","Device:C") and (not q_["lcsc"] or f"{q_['ref'].rstrip('0123456789')}|{q_['value']}|{q_['pkg']}" in old): ks.setdefault((q_["ref"].rstrip("0123456789"),q_["value"],q_["pkg"]),[]).append(q_["ref"])
    todo=[k for k in ks if "|".join(k) not in old]; out={"|".join(k):old["|".join(k)] for k in ks if "|".join(k) in old}
    with cf.ThreadPoolExecutor(4) as ex:
        for k,r,why in ex.map(pick,todo):
            if r: out["|".join(k)]=r; print("|".join(k),"->",r["lcsc"],r["mpn"],r["lib"],r["stock"],r["desc"][:60])
            else: print("NO PART","|".join(k),why,ks[k])
    json.dump(out,open(p,"w"),indent=1,ensure_ascii=False)
