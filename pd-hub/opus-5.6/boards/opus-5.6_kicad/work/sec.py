import sys,re
f,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
L=open(f,errors='replace').read().split('\n')
for i in range(a-1,min(b,len(L))):
    s=L[i].strip()
    if s: print(i+1,re.sub(r'\s{3,}','  | ',s))
