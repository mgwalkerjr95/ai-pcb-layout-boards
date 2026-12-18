from design import *
import pymupdf as fitz
exec('def value(p):'+open('board.py').read().split('def value(p):')[1].split('base=Path')[0])
groups=collections.defaultdict(list)
for p in parts:
 if p.id:groups[p.id].append(p)
with open('../BOM.csv','w',encoding='utf-8-sig',newline='') as ff:
 out=csv.writer(ff)
 out.writerow(['Comment','Designator','Qty','JLCPCB Part #','Manufacturer','MPN','Package','Library type','Stock 2026-12-17','Sourcing note','Part link'])
 for id,ps in groups.items():
  item=stock[id];n=item['stock']
  out.writerow([value(ps[0]),','.join(p.r for p in ps),len(ps),id,item['brand'],item['model'],item['package'],item['type'],n,'Source separately or pre-order' if n<len(ps) else 'Low stock' if n<50 else '',item['url']])
  print(id,value(ps[0]),len(ps),n)
print(len(groups),sum(len(p) for p in groups.values()))
d=fitz.open()
for side in (0,1):
 page=d.new_page(width=1400,height=1190)
 ink=(.05,.16,.24);teal=(0,.42,.44)
 def label(x,y,s,size=11,color=ink,font='helv'):
  page.insert_text((x,y),s,fontsize=size,fontname=font,color=color)
 label(50,40,'STRAIT    /    A0                                      ASSEMBLY     /     0'+str(side+1),13,teal,'hebo')
 label(50,79,('Bottom   /   viewed from below' if side else 'Top   /   component side'),28,ink,'hebo')
 label(974,78,'100 x 80 mm      /      red marker at pad 1 or A1      /      grid 10 mm',12)
 def xy(x,y): return (50+13*(100-x if side else x),110+13*y)
 def rect(x,y,w,h):
  u,v=xy(x,y);return fitz.Rect(u-6.5*w,v-6.5*h,u+6.5*w,v+6.5*h)
 page.draw_rect(rect(50,40,100,80),color=teal,width=1.6,fill=(.97,.985,.99))
 for x in range(10,100,10):
  page.draw_line(xy(x,0),xy(x,80),color=(.83,.88,.9),width=.45)
  label(xy(x,0)[0]-5,103,str(x))
 for y in range(10,80,10):
  page.draw_line(xy(0,y),xy(100,y),color=(.83,.88,.9),width=.45)
  label(25,xy(0,y)[1]+3,str(y))
 for p in parts:
  if not p.id:
   page.draw_circle(xy(p.x,p.y),20.8,color=ink,fill=(1,1,1))
   label(xy(p.x,p.y)[0]-8,xy(p.x,p.y)[1]+4,p.r)
   continue
  for k,x,y,w,h,j,m,o,t in p.pins():
   if j:page.draw_rect(rect(x,y,j,m),color=teal,width=.5,fill=(.87,.94,.93))
  if p.z!=side:continue
  x,y,w,h,z,r=p.box();w-=p.mar;h-=p.mar
  a,b=xy(x,y)
  special=r[0] in 'JUQLFY'
  page.draw_rect(rect(x,y,w,h),color=teal if special else (.31,.43,.51),width=1 if special else .55,fill=(.8,.93,.92) if special else (1,1,1),fill_opacity=.86)
  vert=h>w*1.3
  long,short=(h,w) if vert else (w,h)
  sz=min(15,short*8,long*10.6/fitz.get_text_length(r,fontname='hebo',fontsize=1))
  length=fitz.get_text_length(r,fontname='hebo',fontsize=sz)
  page.insert_text((a+sz*.35,b+length*.5) if vert else (a-length*.5,b+sz*.35),r,fontsize=sz,fontname='hebo',color=ink,rotate=90 if vert else 0)
  if r[0] in 'JUQDY' or p.id in ('C350012','C2833309'):
   for k,u,vv,*_ in p.pins():
    if k in ['1','A1']:page.draw_circle(xy(u,vv),min(2.6,short*1.15),color=None,fill=(.88,.23,.1))
 label(50,1176,'Reference envelopes and drill locations only. Confirm package polarity and machine rotations against pad numbering before assembly.',12)
d.save('../Placement.pdf',deflate=True)
d[0].get_pixmap(matrix=fitz.Matrix(.63,.63)).save('view.png')
