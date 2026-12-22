import sys,re
def pads(f):
    t=open(f).read(); out=[]
    for c in re.split(r'(?=\(pad )',t)[1:]:
        m=re.match(r'\(pad\s+"?([^"\s]*)"?\s+(\w+)\s+(\w+)',c); a=re.search(r'\(at ([^)]*)\)',c); s=re.search(r'\(size ([^)]*)\)',c); d=re.search(r'\(drill ([^)]*)\)',c)
        out.append((m.group(1),m.group(2),m.group(3),a.group(1),s.group(1),d.group(1) if d else ''))
    return out
if __name__=="__main__":
    for f in sys.argv[1:]:
        print("==",f.split('/')[-1]); print('; '.join(f"{p[0] or '-'}:{p[1][:3]} {p[2][:4]} @{p[3]} {p[4]}{' d'+p[5] if p[5] else ''}" for p in pads(f)))
