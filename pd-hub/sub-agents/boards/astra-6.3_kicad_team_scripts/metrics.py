from finish import *
def stats():
    data=defaultdict(list)
    for n,path in rawpathsX():
        if not diff(n):continue
        for a,b in zip(path,path[1:]):
            if a[:3]==b[:3]:continue
            x,y,z,w=a;u,v,l,t=b
            data[n].append((x,y,z,math.hypot(u-x,v-y)/10,int(z!=l),min(w,t)))
    for n in sorted(data):
        if not n.endswith('P'):continue
        m=n[:-1]+('N' if isss(n) else 'M')
        def process(n,m):
            total=sum(i[3] for i in data[n])
            changes=sum(i[4] for i in data[n])
            close=sum(i[3] for i in data[n] if any(abs(i[0]-a)<=5 and abs(i[1]-b)<=5 and i[2]==z for a,b,z,*_ in data[m]))
            return round(total,2),changes,round(close*100/(total+.001))
        a,b=process(n,m),process(m,n)
        print(f'{n:16s}',a,b,'skew',round(a[0]-b[0]+1.6*(a[1]-b[1]),2))
def rawpathsX():
    for line in open(sys.argv[1] if len(sys.argv)>1 else 'route.txt'):
        n,*path=line.strip().split()
        yield n,[tuple(map(int,t.split(','))) for t in path]
if __name__=='__main__': stats()
