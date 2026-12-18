p='design/board.py'
s=open(p).read().replace('42,32','42,31.4').replace("  p.append(pad(n,x,y,w,h,",'''  if c=='701817' and s[1]=='POLYGON':
   if w>h:x+=math.copysign(.03,x);w-=.06
   else:y+=math.copysign(.03,y);h-=.06
  p.append(pad(n,x,y,w,h,''')
s=s.replace("x-6 if not idx","x-6 if not idx").replace("x-7 if not idx else x,y-4.3 if not idx else y+7","x-7 if not idx else x+4.5,y-4.3 if not idx else y+8.8")
s=s.replace("if m['pkg']=='E63':b=3.35","if m['pkg']=='E63':b=3.35").replace("0 if m['ref'][0]=='Z' else 1","0 if m['ref'][0]=='Z' or (m['ref'][0]=='C' and m['pins'][1]['net']!=G) else 1")
s=s.replace("x+(k-.5)*.95","x+(k-.5)*1.05").replace("y+(k-.5)*.95","y+(k-.5)*1.05")
s=s.replace("for j in range(-i,i+1):","for j in sorted(range(-i,i+1),key=abs):").replace("else range(-i,i+1)","else sorted(range(-i,i+1),key=abs)")
s=s.replace("R('100k',v,s+'FB'", "R('100k',v,s+'FB'")
open(p,'w').write(s)
p='index.circuit.tsx'
s=open(p).read().replace('return <footprint>',"""return <footprint insertionDirection={m.ref==='J7'?'from_left':m.ref==='J8'?'from_above':['J1','J2'].includes(m.ref)?'from_top':m.ref.startsWith('J')?'from_bottom':undefined}>""")
s=s.replace('const rot=["GND"].includes(m.pins[0].net)?90:270','const rot=(["GND"].includes(m.pins[0].net) || ["R23","R36","R55"].includes(m.ref))?90:270').replace('sheetSize="ANSI_B"','sheetWidth={550} sheetHeight={458}')
s=s.replace('minTraceWidth={0.11}', 'pcbStyle={{viaHoleDiameter:0.2,viaPadDiameter:0.45}} minTraceWidth={0.1}')
open(p,'w').write(s)
