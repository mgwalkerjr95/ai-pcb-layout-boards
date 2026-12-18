import sys,json
out,prev=sys.argv[1:]
base=open('work/four.dsn').read().split('(wiring')[0].replace('width 110','width 100').replace('width 135','width 100')
f=open('work/'+out+'.dsn','w')
print(base+'(wiring',file=f)
a=json.load(open(prev))
def fmt(x):return str(round(x*1000,2))
fixed=set()
for n,l,w,p in a['tracks']:
 protect='(type protect)' if w==.19 and l=='bottom' else ''
 if protect:fixed.update(tuple(k) for k in [p[0],p[-1]])
 print('(wire (path',l,fmt(w),' '.join(fmt(x)+' '+fmt(y) for x,y in p),') (net',n,')',protect,')',file=f)
for n,x,y in a['vias']:
 print('(via VIA450',fmt(x),fmt(y),'(net',n,')','(type protect)' if (x,y) in fixed else '',')',file=f)
print('))',file=f)
