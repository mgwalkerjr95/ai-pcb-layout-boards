from jlc import q
import re,json
res={}
for v in ["10kΩ","100kΩ","1kΩ","200kΩ","12kΩ","680Ω","18.7kΩ","7.5kΩ","22.1kΩ","49.9kΩ","64.9kΩ","13kΩ","909Ω","178kΩ","15kΩ","20kΩ","2.2kΩ","470Ω","22Ω"]:
    L=[c for c in q(v+" 0402 1%",50) if c["componentSpecificationEn"]=="0402" and re.search(r'(^| )'+re.escape(v)+' ',c.get("describe") or "") and '±1%' in c["describe"] and c["stockCount"]>2000]
    L.sort(key=lambda c:(c["componentLibraryType"]!="base",-c["stockCount"]))
    print(v,[(c["componentCode"],c["componentModelEn"],c["componentLibraryType"],c["stockCount"]) for c in L[:2]])
for v,p,ex in [("33pF","0402","50V"),("330pF","0402","50V"),("220pF","0402","50V"),("2.2nF","0402","50V"),("10nF","0402","50V"),("22nF","0402","50V"),("100nF","0402","50V"),("1uF","0402","16V"),("2.2uF","0402","6.3V"),("4.7uF","0402","6.3V"),("22uF","0603","6.3V"),("22uF","0805","10V"),("15pF","0402","50V"),("10uF","0805","25V")]:
    L=[c for c in q(f"{v} {ex} {p}",50) if c["componentSpecificationEn"]==p and (v+' ') in (c.get("describe") or "")+' ' and c["stockCount"]>2000]
    L.sort(key=lambda c:(c["componentLibraryType"]!="base",-c["stockCount"]))
    print(v,p,[(c["componentCode"],c["componentModelEn"],c["componentLibraryType"],c["stockCount"],c["describe"][:40]) for c in L[:2]])
for k in ["BSS138","19-217/GHC-YR1S2","KT-0603G","KT-0603Y","KT-0603B","19-213/Y2C-CQ2R2L","LTST-C191KGKT","0603 emerald LED"]:
    L=[c for c in q(k,20) if c["stockCount"]>2000]; L.sort(key=lambda c:(c["componentLibraryType"]!="base",-c["stockCount"]))
    print(k,[(c["componentCode"],c["componentModelEn"],c["componentSpecificationEn"],c["componentLibraryType"],c["stockCount"],c["describe"][:50]) for c in L[:3]])
