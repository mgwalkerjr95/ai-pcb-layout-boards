from design import *
def swap(ref,a,b):
    p=parts[ref].pins
    p[str(a)],p[str(b)]=p[str(b)],p[str(a)]
for r in ('U500','U510'):
    swap(r,3,4)
    swap(r,7,8)
swap('U400',6,7)
swap('U400',9,10)
swap('U250',50,51)
swap('C250',1,1)
parts['C250'].pins['2'],parts['C251'].pins['2']=parts['C251'].pins['2'],parts['C250'].pins['2']
for r in ('D500','D510'):
    parts[r].y-=.45
for r in ('D501','D511'):
    parts[r].y-=.25
for r in ('J400','J500','J510'):
    parts[r].x+=.05
# Extra room for B-row transition
parts['D401'].y=11.35
for r in ('D521','D531'):
    parts[r].y=63.2
for r in ('D401','D501','D511'):
    for a,b in [(1,2),(4,5),(6,7),(9,10)]:swap(r,a,b)
for a,b in [(14,15),(20,21)]:swap('U400',a,b)
for r in ('U500','U510'):
    for a,b in [(14,15),(16,17)]:swap(r,a,b)
for r in ('R606','R607'):
    parts[r].x+=.95
for r in ('D501','D511'):
    parts[r].y=67.8
parts['D401'].y=12.0
for ref,dx,dy in [('C220',0,.06),('R200',-.05,0),('C270',.06,0),('R250',0,.05),('C320',0,-.1),('C321',.14,0),('C309',0,.06),('C310',.34,-.2),('C304',-.05,0)]:
    parts[ref].x+=dx;parts[ref].y+=dy
for i in (600,700):
    parts['C'+str(i+4)].x+=1.25
    parts['R'+str(i+2)].x+=.20
    for j in (16,17):parts['C'+str(i+j)].y+=.05
parts['R403'].x=50
parts['R404'].x=51.15
parts['D402'].x=39.6
parts['C614'].rot=180
