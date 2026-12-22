import sys,json,subprocess
def q(kw,n=12,**kwa):
    d={"keyword":kw,"currentPage":1,"pageSize":n,"searchSource":"search","componentAttributes":[]}
    d.update(kwa)
    r=subprocess.run(["curl","-sS","-m","30","-H","Content-Type: application/json","-A","Mozilla/5.0","--data",json.dumps(d),"https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList/v2"],capture_output=True,text=True)
    try: j=json.loads(r.stdout)
    except Exception: print("ERR",r.stdout[:300],r.stderr[:300]); return []
    return ((j.get("data") or {}).get("componentPageInfo") or {}).get("list") or []
if __name__=="__main__":
    for kw in sys.argv[1:]:
        print("##",kw)
        for c in q(kw):
            pr=c.get("componentPrices") or [{}]
            print(c["componentCode"],c["componentModelEn"],"|",c["componentBrandEn"],"|",c["componentSpecificationEn"],"| stk",c["stockCount"],"|",c["componentLibraryType"],"| $",pr[0].get("productPrice"),"|",(c.get("describe") or "")[:140])
