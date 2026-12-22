from engine import *
def output(p,a):
    folder=Path('Orbit.pretty');folder.mkdir(exist_ok=True)
    name=p.footprint.split(':')[1]
    obj=[S('footprint'),name,[S('version'),20260206],[S('generator'),'pcbnew'],[S('layer'),'F.Cu']]
    for b in a:
        if not isinstance(b,list):continue
        k=str(b[0])
        if k in ('fp_line','fp_arc','fp_circle','fp_rect','fp_poly') and (str(get(b,'layer')[1]).endswith('.Fab') or str(get(b,'layer')[1]).endswith('.CrtYd')):obj.append(b)
        elif k in ('pad','model','attr'):obj.append(b)
    (folder/(name+'.kicad_mod')).write_text(dumps(obj))
def courtyard(a):
    if not any(get(b,'layer',[None,''])[1]=='F.CrtYd' for b in a if isinstance(b,list)):
        b=get(a,'fp_rect')
        if not b:return
        left,top=get(b,'start')[1:]
        right,bottom=get(b,'end')[1:]
        for pad in lst(a,'pad'):
            x,y=get(pad,'at')[1:3]
            w,h=get(pad,'size')[1:]
            left=min(left,x-w/2);right=max(right,x+w/2)
            top=min(top,y-h/2);bottom=max(bottom,y+h/2)
        a.append(sex.loads(f'(fp_rect (start {pt(left-.1,top-.1)}) (end {pt(right+.1,bottom+.1)}) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))'))
