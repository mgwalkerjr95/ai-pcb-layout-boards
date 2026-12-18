p='design.py';s=open('design4').read()
s=s.replace("esd(*pt(X,(-4.85 if j<2 or j==4 else -.4)),sig,3+a,z=int(j in (2,3)),fix=True)",'''px=[-2.25,2.25,-2,2,0][j]
   delta=(1 if X>px else -1)
   esd(*pt(px+delta*.60,(-4.75 if j<2 else -3.35 if j<4 else -5.55)),sig,(0 if delta>0 else 2)+a,z=int(j in (2,3)),fix=True)''')
s=s.replace("ac(*pt(3.45,-6.6),p+'T2',a+1)","ac(*pt(2,-6.6),p+'T2',a+1)\n for cp in parts[-2:]:cp.z=1;boxes[-2 if cp==parts[-2] else -1]=cp.box()")
s=s.replace("*diff(p+'T1')[::-1],*diff(p+'R1')[::-1]","*diff(p+'T1'),*diff(p+'R1')").replace('HR1_N HR1_P HT1_N HT1_P','HR1_N HR1_P HT1_P HT1_N')
s=s.replace('HR2_N HR2_P HT2_N HT2_P','HR2_N HR2_P HT2_N HT2_P')
s=s.replace("n,'green','LINK',1.75","n,'green','LINK',3.05")
open(p,'w').write(s)
p='board.py';s=open('board4').read().replace('from pathlib import Path','from pathlib import Path\n'+open('sch.py').read().split('def value(p):')[0][:0]+'def value(p):'+open('sch.py').read().split('def value(p):')[1].split('def line')[0])
s=s.replace("('Value',p.val)","('Value',value(p)),('MPN',p.val),('LCSC',p.id)").replace("nn='' if t==N or not board","if k and t==N:t=nc(p,k)\n  nn='' if t==N or not board")
s=s.replace('out=open(','''def nc(p,k):
 pn=p.names[k].replace('USB3DN_','SS').replace('USB2DN_','HS').split('/PRT_DIS')[0].replace('USB2UP_','UP_').replace('USB3UP_','UP_').replace('/','{slash}')
 return 'unconnected-('+p.r+'-'+pn+'-Pad'+k+')'
for p in parts:
 for k,t in p.n.items():
  if t==N:nets[nc(p,k)]=len(nets)+1
out=open(''')
s=s.replace('y+1.05 if y==77.75 else y','y')
open(p,'w').write(s)
p='sch.py';s=open(p).read().replace('  lib+=f\'(pin {typ}',"""  if (p.r=='J1' and k=='2') or (p.r=='F1' and k=='2') or (p.r in ('L1','L2','L3') and k=='2'):typ='power_out'
  lib+=f'(pin {typ}""");open(p,'w').write(s)
