import re,sys,json,os
groups={}; lines=open('work/simple').read().splitlines()
for s in lines:
 i,stock,c,model,*desc=s.split()
 if i not in ('58','59','683','684','685','686','267','72','357','216','576','74','479','687','68','181'):continue
 for k,reg in [
 ('SMF5.0A',' SMF5[.]?0?A( |-)'),('SMF24A',' SMF24A( |-)'),('SMBJ24A',' SMBJ24A( |-)'),('12V Zener',' BZT52C12S( |-)'),('7A 125V',' 0451007| 0451008'),('25MHz 10pF',' 10pF 25MHz .*3225-4P'),('LED Blue',' Blue .*0603'),('SN74LVC1G17DBVR',' 74LVC1G17.*SOT-23-5| SN74LVC1G17.*SOT-23-5'),('SWD 1x05',' 1x5 .*2.54mm .*Straight.*Pin Headers'),('4u7 13.6A',' XAL7070-472'),('2u2 5A',' XAL4030-222'),('4u7 5A',' XAL4030-472'),('10m 1% 0.5W',' 10mΩ .*1% .*1206 '),('1k 1W',' 1kΩ 1W .*1% .*2512 '),
 ('150u 10V +','( 10V.* 150uF| 150uF.* 10V).*CASE-B'),('10u 50V',' 10uF 50V X[75]R .*1210 '),('47u 10V',' 10V 47uF X[75]R .*1206 '),('15p C0G',' 15pF 50V (NP0|C0G).*0402 '),('33p C0G',' 33pF 50V (NP0|C0G).*0402 '),('4n7',' (4.7nF|4700pF) 50V X7R .*0402 '),('330p 50V',' 330pF 50V .*0402 '),('1n',' (1nF|1000pF) 50V .*0402 ')] if i not in ('683','684','685','686') or '2512' in s else []:
  if re.search(reg,s):groups.setdefault(k,[]).append((int(stock),c,model))
 if i in ('683','684','685','686') and '0402' in s and '±1% ' in s:
  for k in ['12k','200k','4k7','900k','22R','680R','30k9','33k','18k7','62k','22k','49k9','27k4','15k','2k2']:
   if ' '+re.sub(r'k(\d)',r'.\1k',k).rstrip('R')+'Ω ' in s:groups.setdefault(k,[]).append((int(stock),c,model))
opts={k:[c for q,c,m in sorted(v,reverse=True)[:3]] for k,v in groups.items()}
for k,v in groups.items():print(k,','.join(opts[k]),sorted(v,reverse=True)[0][2])
json.dump(opts,open('work/picks','w'))
