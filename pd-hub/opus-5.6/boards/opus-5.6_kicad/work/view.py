"""view.py out.png [x1 y1 x2 y2] [scale] [layers e.g. F,B,In2] [rats]"""
import json,os,sys
from PIL import Image,ImageDraw,ImageFont
d=json.load(open(os.environ['TMPDIR']+'/b.json')); a=sys.argv[1:]; out=a[0]
box=[float(v) for v in a[1:5]] if len(a)>=5 else [0,0,100,80]; S=float(a[5]) if len(a)>5 else 18; LY=(a[6] if len(a)>6 else 'F').split(','); rats='rats' in a
W,Hh=int((box[2]-box[0])*S),int((box[3]-box[1])*S)
im=Image.new('RGB',(W,Hh),(18,20,24)); D=ImageDraw.Draw(im,'RGBA')
q=lambda x,y:((x-box[0])*S,(y-box[1])*S); F=lambda s:ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',max(7,int(s)))
C={'F.Cu':(200,60,50),'B.Cu':(60,110,220),'In1.Cu':(190,160,40),'In2.Cu':(60,170,90)}
D.rectangle([q(0,0),q(100,80)],outline=(230,230,80))
for l in LY[::-1]:
    ln=l+'.Cu'; c=C[ln]
    for z in d['zones']:
        if z['l']==ln:
            m=Image.new('L',(W,Hh),0); mm=ImageDraw.Draw(m); mm.polygon([q(*p) for p in z['p']],fill=90)
            for h in z['h']: mm.polygon([q(*p) for p in h],fill=0)
            cc=c if z['net']!='GND' else tuple(v//2 for v in c); im.paste(Image.new('RGB',(W,Hh),cc),(0,0),m)
    for t in d['tracks']:
        if t[5]==ln:
            w=max(1,t[4]*S); D.line([q(t[0],t[1]),q(t[2],t[3])],fill=c+(230,),width=int(round(w)))
            for x,y in((t[0],t[1]),(t[2],t[3])): X,Y=q(x,y); D.ellipse([X-w/2,Y-w/2,X+w/2,Y+w/2],fill=c+(230,))
for p in d['pads']:
    if p['l']=='F.Cu' and 'F' in LY or p['t'] or p['l']=='B.Cu' and 'B' in LY:
        D.polygon([q(*v) for v in p['p']],fill=(220,150,60,200) if p['net']!='GND' else (120,120,120,200))
        if p['t']: x,y=q(*p['c']); D.ellipse([x-p['h'][0]/2*S,y-p['h'][1]/2*S,x+p['h'][0]/2*S,y+p['h'][1]/2*S],fill=(0,0,0))
for x,y,w,h,*_ in d['npth']: X,Y=q(x,y); D.ellipse([X-w/2*S,Y-h/2*S,X+w/2*S,Y+h/2*S],outline=(255,255,255))
for x,y,w,h,n in d['vias']: X,Y=q(x,y); D.ellipse([X-w/2*S,Y-w/2*S,X+w/2*S,Y+w/2*S],fill=(230,230,230) if n!='GND' else (150,150,150)); D.ellipse([X-h/2*S,Y-h/2*S,X+h/2*S,Y+h/2*S],fill=(0,0,0))
if 'nocrt' not in a:
  for r,ps in d['crt'].items():
    for p in ps:
        D.polygon([q(*v) for v in p],outline=(200,80,200)); xs=[v[0] for v in p]; ys=[v[1] for v in p]; w=min(max(xs)-min(xs),6)
        D.text(q((max(xs)+min(xs))/2,(max(ys)+min(ys))/2),r,fill=(255,255,255),anchor='mm',font=F(min(S*.75,w*S/2.6)))
if S>=40:
    for p in d['pads']:
        x,y=q(*p['c']); p['n'] and 0<x<W and 0<y<Hh and D.text((x,y),p['n'],fill=(0,0,0),anchor='mm',font=F(S*.2))
if rats:
    N={}
    for p in d['pads']:
        if p['net'] and p['net']not in('GND','+24V','+5V','+3V3','+1V2') : N.setdefault(p['net'],{})[p['r']+p['n']]=p['c']
    for n,v in N.items():
        v=list(v.values()); 
        if len(v)<2: continue
        done=[v.pop()]
        while v:
            a_,b_=min(((x,y) for x in done for y in v),key=lambda t:(t[0][0]-t[1][0])**2+(t[0][1]-t[1][1])**2); D.line([q(*a_),q(*b_)],fill=(90,220,255,150),width=1); v.remove(b_); done.append(b_)
im.save(out if out.endswith('.png') else out+'.png')
