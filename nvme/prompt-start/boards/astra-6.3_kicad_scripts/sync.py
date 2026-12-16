exec(open('change.py').read().split("rep('layout")[0])
a=open('layout.py').read()
i=a.index('def electrical')
a=a[:a.index('def place')]+a[i:]+'\n'+a[a.index('def place'):i]
open('layout.py','w').write(a)
rep('layout.py',[
('if n:item.append(s.loads(net(n)))',"""item.append(s.loads(net(n if n else 'unconnected-('+ref+'-'+names[i].replace('/','{slash}')+'-Pad'+i+')')))"""),
("""item.append(s.loads('(pintype "passive")'))""","""item.append(s.loads(f'(pintype "{electrical(ref,i)}")'))"""),
("if back:pr=pr.replace", """pr+=f'(property "Manufacturer part" "{mp}" (at 0 0)(layer "F.Fab")(hide yes)(effects(font(size .7 .7)(thickness .1))))'
 if back:pr=pr.replace"""),
("fo=clean(fo)","fo=clean(fo)\n if ref=='H1':one(fo,'attr').remove(s.Symbol('exclude_from_bom'))")])
rep('schematic.py',[('yy=-h+3+j*pitch','yy=round(-h+3+j*pitch)'),('185,11.2','185,11')])
