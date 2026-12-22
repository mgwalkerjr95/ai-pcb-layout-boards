import json,os,collections,math,re
import numpy as np
from scipy.optimize import linear_sum_assignment
b=json.load(open(os.environ['TMPDIR']+'/b.json')); P=collections.defaultdict(list); pin={}
for p in b['pads']:
    if p['r']=='U70': pin[int(p['n'])]=p['c']
    else: P[p['net']].append((p['r'],p['c']))
t=open('../gen/design.py').read(); i=t.index('MCUL=('); j=t.index('for a,n,h in MCUL'); M=eval(t[i+5:j])
fixed={'NRST','SWDIO','SWCLK','CC1_1','CC2_1','CC1_2','CC2_2','I2C_SCL','I2C_SDA','HUB1_SMCLK','HUB1_SMDAT','HUB2_SMCLK','HUB2_SMDAT','LED_FAULT_N'}
adc={'VBUS_SNS_1','VBUS_SNS_2','VIN_SNS','VBUS_DET'}; ADC={11,12,13,14,15,16,17,18,19,20,21,22,24}; inp={'EFUSE_FLT_N_1','EFUSE_FLT_N_2','BUCK_INT_N','PROT_FLT_N'}
pull={'R71','R72','R73','R74','R75','R76','R77','R78','R79','R80','R81','R82','C74'}
sig=[(n,int(a)) for a,n,h in M if n not in fixed]; free=[k for k in pin if k not in(4,5,6,7) and k not in{int(a) for a,n,h in M if n in fixed}]
C=np.full((len(sig),len(free)),1e6)
for a,(n,old) in enumerate(sig):
    L=[c for r,c in P.get('/'+n,[])+P.get('/MCU/'+n,[]) if r not in pull]
    if not L: L=[(42,37.0)]
    for k,q in enumerate(free):
        if n in adc and q not in ADC or q in(2,3) and n not in inp: continue
        x,y=pin[q]; dx,dy=x-40,y-46; s=1.8
        if abs(dx)>abs(dy): x+=s*np.sign(dx)
        else: y+=s*np.sign(dy)
        near=min(math.dist((x,y),c) for c in L); ce=(sum(c[0] for c in L)/len(L),sum(c[1] for c in L)/len(L))
        C[a,k]=.6*near+.4*math.dist((x,y),ce) if n!='SMB_PU' else math.dist((x,y),(42,38))
r,c=linear_sum_assignment(C); new={sig[a][0]:free[k] for a,k in zip(r,c)}
print(sum(C[a,free.index(o)] for a,(n,o) in enumerate(sig)),C[r,c].sum())
s='MCUL=('+','.join(f"('{new.get(n,int(a))}','{n}',{h})" for a,n,h in M)+')\n'; print(sorted((v,k) for k,v in new.items()))
if 'w' in os.sys.argv: open('../gen/design.py','w').write(t[:i]+s+t[j:])
