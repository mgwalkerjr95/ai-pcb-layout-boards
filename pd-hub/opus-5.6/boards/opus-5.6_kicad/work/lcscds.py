import sys,subprocess,json
for c in sys.argv[1:]:
    r=subprocess.run(["curl","-sS","-m","30","-A","Mozilla/5.0","https://wmsc.lcsc.com/ftps/wm/product/detail?productCode="+c],capture_output=True,text=True).stdout
    try: j=json.loads(r)['result']
    except Exception as e: print(c,'err',r[:100]); continue
    u=(j.get('pdfUrl') or '').split('?')[0]
    print(c,j.get('productModel'),j.get('encapStandard'),u)
    if u:
        subprocess.run(["curl","-sSL","-m","60","-A","Mozilla/5.0","-o",f"../ref/{c}.pdf",u]); subprocess.run(["pdftotext","-layout",f"../ref/{c}.pdf",f"../ref/{c}.txt"])
