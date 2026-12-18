# Additional bleed on the upstream VBUS sensor. Use two preferred resistor values for 899 kOhm.
pg(2)
r=next(a for a in parts.values() if a['val']=='900k')
r['val']='887k'
p=r['pads'][0]
npads['PC_DET'].remove(p);p['n']='PC_SNS';npads[p['n']].append(p)
res('12k','PC_SNS','PC_DET',44.85,17.25,0,1)
res('10k','PCVB',G,54.4,6.14)
tr('PCVB',.18,(53.9,6.14),(53.9,7.2));tr(G,.18,(54.9,6.14),(54.9,7.2));tr('PC_SNS',.16,(43.2,17.25),(44.35,17.25),b=1);tr('PC_DET',.16,(45.35,17.25),(47.2,17.25),b=1)
ids={'483930003':3197928,'2u2 5A':19191629,'SN74LVC1G17DBVR':202202,'TPS2051BDBVR':24593,'DM1AA-SF-PEJ(82)':506790,'7A 63V':142876,'SMBJ24A':123819,'12V Zener':14643,'SMF5.0A':193402,'SMF24A':169430,'100u 50V +':445063,'25MHz 10pF':403946,'SWD 1x05':124379,'LED Blue':2288,'4u7 13.6A':3911513,'4u7 5A':19191688,'1k 1W':844886,'10m 1% 0.5W':188070,'150u 10V +':696794,'10u 50V':337485,'47u 10V':96123,'15p C0G':1548,'33p C0G':1562,'1n':1523,'4n7':1538,'330p 50V':13533,'12k':25752,'887k':409935,'22R':25092,'2k2':25879,'4k7':25900,'33k':25779,'15k':25756,'200k':25764,'22k':25768,'62k':2909375,'680R':137948,'49k9':137969,'18k7':11476,'27k4':26971,'30k9':270615}
for a in parts.values():
 v=a['val']
 if v in ids:a['lid']='C'+str(ids[v])
 l=a['lid']
 if l:
  a['mpn']=json.load(open('work/stock/'+l))[2]
  if v in ['SN74LVC1G17DBVR','DM1AA-SF-PEJ(82)']:a['val']=a['mpn']
 if v=='2u2 5A':a['val']='2u2 6.1A'
 if v=='4u7 5A':a['val']='4u7 4.6A'
 if v=='10m 1% 0.5W':a['val']='10m 1% 1W'
 if v=='7A 63V':
  a['val']='8A 125V';a['fp']='Fuse_2410'
  a['x']-=.025
  for j,p in enumerate(a['pads']):
   p['w']=p['W']=2.20;p['x']=(-1 if j==0 else 1)*2.16;p['X']=round(a['x']+p['x'],3)
for ref,lid,val in [('R23','C852472','100k 0.1%'),('R24','C850842','18k7 0.1%'),('R35','C2904216','9m 1% 1W'),('R47','C2904216','9m 1% 1W')]:
 a=parts[ref];a['val']=val;a['lid']=lid;a['mpn']=json.load(open('work/stock/'+lid))[2]
for r,l in [('J1','C19842569'),('U3','C2155924'),('U8','C544517'),('U9','C544517')]:
 a=parts[r];a['lid']=l;a['val']=a['mpn']=json.load(open('work/stock/'+l))[2]
