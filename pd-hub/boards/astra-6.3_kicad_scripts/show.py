import glob,json,sys
for f in sorted(glob.glob("stock/*")):
 if len(sys.argv)>1 and not any(x in f for x in sys.argv[1:]):continue
 print(f[6:], ' '.join(a['model']+' '+a['lcsc']+' '+str(a['stock']) for a in sorted(json.load(open(f)),key=lambda i:-i['stock'])[:3]))
