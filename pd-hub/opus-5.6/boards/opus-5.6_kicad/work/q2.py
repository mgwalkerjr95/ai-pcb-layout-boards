import sys; from jlc import q
for kw in sys.argv[1:]:
    print("##",kw)
    L=[c for c in q(kw,25) if (c["stockCount"] or 0)>50]
    L.sort(key=lambda c:(c["componentLibraryType"]!="base",-c["stockCount"]))
    for c in L[:6]:
        pr=c.get("componentPrices") or [{}]
        print(" ",c["componentCode"],c["componentModelEn"],"|",c["componentBrandEn"],"|",c["componentSpecificationEn"],"|",c["stockCount"],"|",c["componentLibraryType"],"|",pr[0].get("productPrice"),"|",(c.get("describe") or "")[:120])
