from finish import *
load(['usb','mcu','rails','pd','hubs'])
for p in sys.argv[1:]:
    import finish
    orig=rawpaths
    finish.rawpaths=lambda:orig(p)
    vs,ss=parsepaths()
    print(p)
    for z in (0,1):
        s=[k for k in ss if k[5]==z]
        g=np.array([sh.LineString([(k[1],k[2]),(k[3],k[4])]) for k in s])
        i,j=sh.STRtree(g).query(g,predicate='dwithin',distance=.1999)
        for a,b in zip(i,j):
            if a<b and s[a][0]!=s[b][0]:print(s[a][:-2],s[b][:-2])
