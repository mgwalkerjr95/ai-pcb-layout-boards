"""Live JLCPCB stock/price of every LCSC number in the netlist -> work/stock.json"""
import json,os,urllib.request,xml.etree.ElementTree as ET,concurrent.futures as cf
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
L=sorted({q.text for q in ET.parse(ROOT+"/work/netlist.xml").getroot().iter("field") if q.get("name")=="LCSC" and q.text})
def q(c):
    for _ in range(3):
        try:
            r=urllib.request.Request("https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList/v2",json.dumps({"keyword":c,"currentPage":1,"pageSize":10}).encode(),{"Content-Type":"application/json","User-Agent":"Mozilla/5.0"})
            for x in json.load(urllib.request.urlopen(r,timeout=30))["data"]["componentPageInfo"]["list"] or []:
                if x["componentCode"]==c: return c,dict(stock=x["stockCount"],lib={"base":"Basic","expand":"Extended"}.get(x["componentLibraryType"],""),price=(x["componentPrices"] or [{}])[0].get("productPrice"),mpn=x["componentModelEn"],pkg=x["componentSpecificationEn"],desc=x.get("describe"))
        except Exception as e: err=e
    return c,{}
with cf.ThreadPoolExecutor(6) as ex: d=dict(ex.map(q,L))
json.dump(d,open(ROOT+"/work/stock.json","w"),indent=1); 
for c,v in d.items():
    if not v or v["stock"]<500: print(c,v)
print(len(d),"parts")
