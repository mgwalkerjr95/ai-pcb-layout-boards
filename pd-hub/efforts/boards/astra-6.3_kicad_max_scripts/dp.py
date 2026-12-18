from board import *
readrouting('work/result')
exec(open('work/patch.py').read())
p='PCD_P'
tracks[:]=[a for a in tracks if not (a[0]==p and (a[1]==0 and 9<a[4]<19 and a[6]<20 or a[1]==1 and a[3]>=48.05 or a[1]==1 and a[3]==47.8 and a[4]==6))]
vias[:]=[a for a in vias if a[1:3]!=(50.9,9.9)]
generate()
raw=open('work/data').read().split('route ')
for l in raw[1:]:print(l[:180])
