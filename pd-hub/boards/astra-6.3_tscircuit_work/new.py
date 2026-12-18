p='design/draw.py'
s=open(p).read().replace("W,H=1400", """from reportlab.pdfbase.ttfonts import TTFont
import reportlab,reportlab.pdfbase.pdfmetrics as fonts
for name,font in [('Vera','Vera.ttf'),('VeraBold','VeraBd.ttf')]:
 fonts.registerFont(TTFont(name,os.path.join(os.path.dirname(reportlab.__file__),'fonts',font)))
W,H=1400""").replace("'Helvetica-Bold' if b else 'Helvetica'","'VeraBold' if b else 'Vera'").replace('dy,','dy,')
open(p,'w').write(s)
p='design/sheets.py'
s=open(p).read().replace('assert all','''at('U7',-4.07,-4);at('L3',-1.43,-4);at('Y3',-4.2,3);at('C78',-1.8,3)
at('J8',-4,1);at('R74',-4,-2)
for j in range(2):
 for i,(x,y) in enumerate([(3.5,2.3),(3.5,-1),(-6,-5),(-4.3,-5),(-2.5,-5),(2.02,-5)]):at('R'+str(8+j*6+i),x,y)
 at('Y'+str(j+1),4.42,-5);bank(42+j*26,43+j*26,6.82,-5)
 for num,x,y in [(103,.5,.6),(104,1,6),(114,7,2.2),(115,2,-1.8),(116,5,-1.8),(117,9,-4)]:
  at('C'+str(num+23*j),x,y)
 at('R'+str(29+19*j),4.6,-2.6);at('R'+str(31+19*j),9.6,-3)
 at('R'+str(66+4*j),3.6,.3)
assert all''')
open(p,'w').write(s)
