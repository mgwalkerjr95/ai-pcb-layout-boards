"""BOM (JLCPCB format + full), CPL from KiCad position file, stock snapshot + exceptions from work/stock.json when present."""
import csv,json,os,re,sys,xml.etree.ElementTree as ET
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
t=ET.parse(ROOT+"/work/netlist.xml").getroot(); G={}
st=json.load(open(ROOT+"/work/stock.json")) if os.path.exists(ROOT+"/work/stock.json") else {}
key=lambda r:(re.sub(r"\d","",r),int(re.sub(r"\D","",r)))
for c in t.find("components"):
    f={q.get("name"):q.text for q in (c.find("fields") if c.find("fields") is not None else [])}
    if any(p.get("name") in("exclude_from_bom","dnp") for p in c.findall("property")): continue
    k=(f.get("LCSC") or "NONE:"+c.get("ref")); g=G.setdefault(k,dict(refs=[],value=c.find("value").text,fp=c.find("footprint").text.split(":")[-1],mpn=f.get("MPN") or "",mfr=f.get("Manufacturer") or "",desc=f.get("Description") or "")); g["refs"].append(c.get("ref"))
rows=sorted(G.items(),key=lambda x:key(sorted(x[1]["refs"],key=key)[0]))
with open(ROOT+"/fab/bom_jlcpcb.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["Comment","Designator","Footprint","JLCPCB Part #"])
    for k,g in rows: w.writerow([g["value"],",".join(sorted(g["refs"],key=key)),g["fp"],"" if k.startswith("NONE") else k])
with open(ROOT+"/fab/parts_list.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["Qty","References","Value","Manufacturer","MPN","LCSC","Package","JLCPCB library","JLCPCB stock","Unit price USD","Note"])
    tot=0
    for k,g in rows:
        s=st.get(k,{}); n=len(g["refs"]); q=s.get("stock"); note="" if q is None else ("NOT IN STOCK" if q==0 else "low stock" if q<max(100,20*n) else "")
        if k.startswith("NONE"): note="no JLCPCB part"
        w.writerow([n," ".join(sorted(g["refs"],key=key)),g["value"],g["mfr"],g["mpn"],"" if k.startswith("NONE") else k,g["fp"],s.get("lib",""),"" if q is None else q,s.get("price",""),note]); tot+=n*(s.get("price") or 0)
print("BOM lines",len(rows),"parts",sum(len(g["refs"]) for _,g in rows),"cost ~%.2f USD (1-off prices)"%tot,"no LCSC:",[k for k,_ in rows if k.startswith("NONE")])
p=ROOT+"/fab/pos_raw.csv"
if os.path.exists(p):
    bom={r for _,g in rows for r in g["refs"]}
    with open(p) as f,open(ROOT+"/fab/cpl_jlcpcb.csv","w",newline="") as o:
        w=csv.writer(o); w.writerow(["Designator","Mid X","Mid Y","Layer","Rotation"]); n=0
        for r in csv.DictReader(f):
            if r["Ref"] in bom: w.writerow([r["Ref"],r["PosX"]+"mm",r["PosY"]+"mm",r["Side"].capitalize(),r["Rot"]]); n+=1; bom.discard(r["Ref"])
    os.remove(p); print("CPL",n,"missing",sorted(bom))
