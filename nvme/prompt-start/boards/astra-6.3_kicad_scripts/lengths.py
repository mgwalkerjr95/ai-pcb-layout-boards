from route import *
l=collections.Counter()
for n,z,w,x,y,X,Y in lines:l[n.replace('C_','_')]+=hypot(X-x,Y-y)
for n in ['TX1','TX2','RX1','RX2','PRX0','PTX0','PRX1','PTX1','REF']:
 x,y=l[n+'_P'],l[n+'_N']
 print(n,round(x,3),round(y,3),round(x-y,3))
