"""Relative sheet positions for the tscircuit editor."""
import json
d=json.load(open('design/hub.json'))
xy={}
def row(names,x,y,dx=1.65):
 for i,k in enumerate(names.split()):xy[k]=[x+dx*i,y]
def at(r,x,y):xy[r]=[x,y]
def bank(i,j,x,y):row(' '.join('C'+str(n) for n in range(i,j+1)),x,y)
row('J1 F1 Q1 R1 D1 D2',-7,10,3)
row('C1 C3 C4 C5 C10 C11 C12',-5,7)
for x,i in [(-6,0),(3,1)]:
 at('U'+str(i+5),x,3)
 for k in range(2):at('R'+str(2+2*i+k),x-3,4-2*k)
 at('L'+str(i+1),x+2.2,5)
 at('C'+str(2+i*7),x+2.2,2)
bank(6,8,-7,-.5);bank(13,16,0,-.5)
row('U7 L3 C17 R6 R7',-4,-4,2.5)
for i in range(2):
 h=i*26;s=i*6
 at('U'+str(i+1),0,0)
 for j,n in enumerate([[18,21,22,24,25,27,28,30,32],[19,20,23,26,29,31,33]]):
  row(' '.join('C'+str(u+h) for u in n),-6+j,5+j*2.3,1.45)
 for j in range(4):
  bank(34+h+2*j,35+h+2*j,(-8 if j<2 else 6),2-4*(j%2))
 row(' '.join('R'+str(8+s+k) for k in range(6)),-5,-5)
 row('Y'+str(i+1)+' C'+str(h+42)+' C'+str(h+43),4,-5,2)
row('U8 U9',-3,-9,6);row('C70 C72 C71 C74 C73 C75',-4,-11)
row('U3 J7',0,0,8);row('Y3 C78 C79',-4,3,2)
row('C76 C77',-6,0);at('R20',-3,-1)
bank(80,85,-4,6);bank(86,90,-4,-4);row('R21 R22 R23 R24 R25',-4,-7)
for j,(idx,z,b) in enumerate([(2,1,91),(5,3,95),(6,5,118)]):
 at('J'+str(idx),-6,1);row('Z'+str(z)+' Z'+str(z+1),-6,-3,4)
 at('U'+str(10+j),0,1);at('U'+str(13+j),6,1)
 at('C'+str(b),-3,2);bank(b+1,b+2,0,5)
 if not j:
  row('R26 R27 C94 D3',0,-3,2.3);continue
 row('U'+str(15+2*j)+' U'+str(16+2*j),2,-3,5)
 bank(b+3,b+4,4,-5.3)
 row(' '.join('R'+str(i+(j-1)*19) for i in range(28,33)),-6,-6)
for j in range(2):
 s=j*19;b=100+j*23
 at('U'+str(j+21),-2,3);at('U'+str(j+24),4,2)
 at('Q'+str(j+2),4,-4);at('D'+str(j+4),7,-4)
 at('L'+str(j+4),-2,6);bank(b,b+1,-.1,6)
 for i,(x,y) in enumerate([(-5,5),(-5,2.5),(-5,.1),(.8,3.5),(-1,-.5),(2,-.5),(6.5,4),(6.5,1),(9,3),(7,-1.5),(9,-1.5),(4,-1),(1,-4),(10,-4)]):at('R'+str(s+33+i),x,y)
 bank(b+2,b+4,-3,9);bank(b+5,b+8,-9,6.5);bank(b+9,b+13,-8,-3);bank(b+14,b+17,-3,-6)
 row('J'+str(j+3)+' U'+str(26+j)+' U'+str(28+j),-4,1,5)
 row('Z'+str(7+j*2)+' Z'+str(8+j*2),-4,-2.5,5)
 bank(141+4*j,144+4*j,-3,4);row(' '.join('R'+str(66+4*j+k) for k in range(4)),-2,-5)
at('U4',0,0);at('J8',6,1);bank(149,152,-3,5);row('C153 R74 R75 R76 R77',-4,-5)
for i in range(9):
 at('R'+str(i+78),2*i-8,1.5);at('D'+str(i+6),2*i-8,-1)
at('U7',-4.07,-4);at('L3',-1.43,-4);at('Y3',-4.2,3);at('C78',-1.8,3)
at('J8',-4,1);at('R74',-4,-2)
for j in range(2):
 for i,(x,y) in enumerate([(3.5,2.3),(3.5,-1),(-6,-5),(-4.3,-5),(-2.5,-5),(2.02,-5)]):at('R'+str(8+j*6+i),x,y)
 at('Y'+str(j+1),4.42,-5);bank(42+j*26,43+j*26,6.82,-5)
 for num,x,y in [(103,.5,.6),(104,1,6),(114,7,2.2),(115,2,-1.8),(116,5,-1.8),(117,9,-4)]:
  at('C'+str(num+23*j),x,y)
 at('R'+str(29+19*j),4.6,-2.6);at('R'+str(31+19*j),9.6,-3)
 at('R'+str(66+4*j),3.6,.3)
for j in (0,1):
 at("C"+str(101+j*23),2.45,6);at("U"+str(26+j),.93,1);at("U"+str(28+j),5.7,2.5);at("R"+str(66+j*4),3.68,.3);at("C"+str(143+j*4),3.5,4)
at("J8",-4.49,1);at("U4",.5,0)
assert all(m['ref'] in xy for m in d['parts'])
json.dump(xy,open('design/positions.json','w'),indent=1)
