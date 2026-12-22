from engine import *
import engine as e
load(['rails','hubs','usb','pd','mcu'])
def effects(sz=1.27,align='',hide=False,bold=False):
    return f'(effects (font (size {sz} {sz}) {"(bold yes)" if bold else ""}) {"(justify "+align+")" if align else ""} {"hide" if hide else ""})'
def prop(key,val,x,y,hide=False,h=1.27,align=''):
    return f'(property {q(key)} {q(val)} (at {pt(x,y)} 0) {effects(h,align,hide)})'
def line(coords,width=.254):
    return '(polyline (pts '+''.join('(xy '+pt(x,y)+')' for x,y in coords)+f') (stroke (width {width}) (type default)) (fill (type none)))'
def box(x,y,w,h,width=.254):
    return f'(rectangle (start {pt(x,y)}) (end {pt(x+w,y+h)}) (stroke (width {width}) (type default)) (fill (type background)))'
def text(val,x,y,h=1.5,bold=False,angle=0):
    return f'(text {q(val)} (exclude_from_sim no) (at {pt(x,y)} {angle}) {effects(h,"left",False,bold)} (uuid "{uid(str(x)+str(y)+val)}"))\n'
def rule(x,y,w):
    return f'(polyline (pts (xy {pt(x,y)}) (xy {pt(x+w,y)})) (stroke (width 0.3) (type default) (color 25 111 128 1)) (fill (type none)) (uuid "{uid("rule"+str(x)+str(y))}"))\n'
def sym(p):
    nums=p.nums;small=len(nums)==2
    body='';coords={}
    k=p.ref[0]
    name='Orbit:'+p.ref
    if small:
        coords={nums[0]:(-5.08,0,0,2.54),nums[1]:(5.08,0,180,2.54)}
        if k=='R':body+=box(-2.54,1.016,5.08,-2.032)
        elif k=='C':
            for m in [-1,1]:
                body+=line([(2.54*m,0),(.55*m,0)])+line([(.55*m,-1.8),(.55*m,1.8)],.45)
            if p.names.get(nums[0])=='+':body+=line([(-2,1.1),(-1,1.1)])+line([(-1.5,.6),(-1.5,1.6)])
        elif k=='L':
            for i in range(4):
                x=-2.54+i*1.27
                body+=f'(arc (start {pt(x,0)}) (mid {pt(x+.635,.635)}) (end {pt(x+1.27,0)}) (stroke (width 0.3) (type default)) (fill (type none)))'
        elif k=='D':
            body+=line([(-2.54,0),(2.54,0)])+line([(1.27,1.27),(1.27,-1.27),(-1.27,0),(1.27,1.27)])+line([(-1.27,1.27),(-1.27,-1.27)])
            if cat(p)==8:
                for u in [-.15,.8]:
                    body+=line([(u,-1.4),(u-1,-2.4),(u-.5,-2.32)])
            elif p.names.get('1')!='K':body+=line([(-1.27,1.27),(-1.27,-1.27),(1.27,0),(-1.27,1.27)])
        else:body+=box(-2.54,1,5.08,-2)
        top=3.81;bottom=5.08
    else:
        lim=(len(nums)+1)//2
        top=(lim-1)*3.81/2+3.175
        bottom=top
        body=box(-20.32,top,40.64,-top*2)
        for j,num in enumerate(nums):
            i=j if j<lim else len(nums)-1-j
            coords[num]=(-25.4 if j<lim else 25.4,top-3.175-3.81*i,0 if j<lim else 180,5.08)
    s=f'(symbol {q(name)} (pin_numbers {"hide" if small else ""}) (pin_names (offset 1.016) {"hide" if small else ""}) (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
    s+=prop('Reference',re.sub('[0-9]','',p.ref),0,top+4)+prop('Value',p.value,0,top+1.5)+prop('Footprint',p.footprint,0,0,True)
    s+=f'(symbol "{p.ref}_0_1" {body})(symbol "{p.ref}_1_1"\n'
    for num,(x,y,r,l) in coords.items():
        label=p.names.get(num,'~')
        s+=f'(pin passive line (at {pt(x,y)} {r}) (length {l}) (name {q(label)} {effects(1.05)}) (number {q(num)} {effects(1.05)}))\n'
    return s+'))\n',name,coords,top,bottom
def draw(p,x,base):
    lib,name,pinpos,top,bottom=sym(p)
    x=round(x/1.27)*1.27
    y=round((base+top+(2 if len(p.nums)==2 else 7.62)+(0 if len(p.nums)==2 else -top+3.175))/1.27)*1.27+(0 if len(p.nums)==2 else top-3.175)
    s=f'(symbol (lib_id {q(name)}) (at {pt(x,y)} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{uid(p.ref)}")'
    small=len(p.nums)==2
    s+=prop('Reference',p.ref,x,y-(3.81 if small else top+5.08),h=1.524)
    s+=prop('Value',p.value,x,y+(4.1 if small else -top-2.54))
    for k,v in [('Footprint',p.footprint),('Datasheet',p.url),('MPN',p.mpn),('LCSC',p.lcsc),('Description',p.desc)]:
        s+=prop(k,v,x,y,True)
    conns=''
    for n,(dx,dy,r,l) in pinpos.items():
        s+=f'(pin {q(n)} (uuid "{uid(p.ref+n+"pin")}"))'
        a=x+dx;b=y-dy;net=p.pins.get(n);tag=p.ref+'.'+n
        if net:
            c=a+(-1 if dx<0 else 1)*(6.35 if small else 3.81)
            conns+=f'(wire (pts (xy {pt(a,b)}) (xy {pt(c,b)})) (stroke (width 0) (type default)) (uuid "{uid(tag+"w")}"))\n'
            conns+=f'(global_label {q(net)} (shape bidirectional) (at {pt(c,b)} {180 if dx<0 else 0}) {effects(1.1,"right" if dx<0 else "left")} (uuid "{uid(tag+"l")}"))\n'
        else:conns+=f'(no_connect (at {pt(a,b)}) (uuid "{uid(tag+"nc")}"))\n'
    s+=f'(instances (project "Orbit" (path "/{uid("root")}/{uid(page(p))}" (reference "{p.ref}") (unit 1)))))\n'
    return lib,s+conns,y+bottom-base+4
def head(sheet,title,size):
    return f'''(kicad_sch (version 20231120) (generator "eeschema") (uuid "{uid(sheet)}")
    (paper "{size}") (title_block (title {q(title)}) (rev "A0") (company "ORBIT    /    USB 3.2 Gen 1") (comment 1 "24 V DC     /     105 W    /    engineering review"))\n'''
titles=['Overview','DC entry and supply rails','USB5744 hub cascade','Full-size SD reader','Computer uplink','Downstream USB data','C1 programmable source','C2 programmable source','Control and indicators']
summaries=['','24 V input   /   centre positive   /   6 A nominal protection     •     5.106 V buck feeds the CDP switches and logic rails.',
'Root P2 → C1     /     P3 → tier 2     /     P4 → SD     •     Tier 2 P1 → A1     /     P2 → A2     /     P3 → C2.',
'Root P4 enables the bridge. SD_VUHS tracks the card I/O voltage. Route clock through R302.',
'Self-powered UFP. H_VBUS is used only for attachment sensing. There is no local VBUS source on J400.',
'HD3SS3212    /    SEL high on CC1     •     Type-A charging handshake in U250. Port power switches on sheet 02.',
'UCPD2    /    TPS 0x74    /    TCPP 0x34     •     5, 9, 15 V at 3 A or 20 V at 2.25 A. Enable after attach.',
'UCPD1    /    TPS 0x75    /    TCPP 0x35     •     5, 9, 15 V at 3 A or 20 V at 2.25 A. Enable after attach.',
'SWD    /    UCPD1 and UCPD2    /    I2C2 for source channels    /    I2C3 for hub management.']
def groups(j):
    def num(p):return int(p.ref[1:])
    if j==1:return [('Input protection',lambda p:num(p)<(102 if p.ref[0]=='C' else 107 if p.ref[0]=='R' else 101 if p.ref[0]=='U' else 102)),('5 V conversion',lambda p:num(p)<(113 if p.ref[0]=='C' else 110 if p.ref[0]=='R' else 102)),('Logic regulators',lambda p:num(p)<(122 if p.ref[0]=='C' else 115 if p.ref[0]=='R' else 104 if p.ref[0]!='D' else 102)),('CDP power switches',lambda p:True)]
    if j==2:return [('Root hub    /    autonomous',lambda p:num(p)<250),('Second tier    /    SMBus',lambda p:True)]
    if j==3:return [('USB bridge and clock',lambda p:p.ref[0] not in 'JD' and not (p.ref[0]=='R' and num(p)>=310)),('Card socket and protection',lambda p:True)]
    if j==4:return [('Receptacle and ESD',lambda p:p.ref[0] in 'JD'),('Orientation and host detection',lambda p:True)]
    if j==5:return [('C1',lambda p:num(p)<510),('C2',lambda p:num(p)<520),('A1',lambda p:num(p)<530),('A2',lambda p:True)]
    if j in (6,7):return [('Buck-boost converter',lambda p:(p.ref[0]=='U' and num(p)%100==0) or (p.ref[0]=='C' and num(p)%100<14) or (p.ref[0]=='R' and num(p)%100<=3) or p.ref[0]=='L'),('Gate, VCONN and monitor',lambda p:True)]
    return [('Controller and SWD',lambda p:p.ref[0] not in 'DR' or num(p)>=810),('Indicators',lambda p:True)]
def makepage(j):
    name=pages[j];grp=groups(j);lib='';schem=''
    full=j in (1,2,3,5)
    width=558.8 if full else 381
    hmax=367 if full else 245
    schem+=text('ORBIT    /    '+f'{j+1:02}     '+titles[j],17.78,21.59,3.3,True)+text(summaries[j],17.78,30.48,1.7)
    schem+=rule(17.78,35.56,width)
    pp=[p for p in parts.values() if cat(p)==j]
    for i,(title,f) in enumerate(grp):
        group=[p for p in pp if f(p)]
        pp=[p for p in pp if not f(p)]
        x0=17.78+i*width/len(grp);w=width/len(grp)
        schem+=text(title,x0+2.54,44.45,2.2,True)+rule(x0+2.54,50.8,w-5.08)
        big=[p for p in group if len(p.nums)>2]
        little=[p for p in group if len(p.nums)<=2]
        # Each functional group has an active block followed by its local two-terminal networks.
        cols=2 if w>205 else 1
        heights=[57.15]*cols
        for p in big:
            col=heights.index(min(heights))
            x=x0+(col+.5)*w/cols
            l,s,d=draw(p,x,heights[col]);heights[col]+=d+2.54
            lib+=l;schem+=s
        y=max(heights)+2.54
        cols=4 if w>205 else (3 if w>164 else 2)
        for index,p in enumerate(little):
            x=x0+(index%cols+.5)*w/cols;v=y+15.24*(index//cols)
            l,s,d=draw(p,x,v);lib+=l;schem+=s
        print(name,title,round(y+15.24*math.ceil(len(little)/cols),1),'/',hmax)
    a=head('file'+name,titles[j],'A2' if full else 'A3')+'(lib_symbols '+lib+')\n'+schem+')\n'
    Path(name+'.kicad_sch').write_text(a)
    return lib
def root():
    a=head('root','System index','A3')+'(lib_symbols)\n'
    a+=text('ORBIT     /     USB-C PD hub',24,25,5,True)+text('24 V DC     •     6 A     /     2 × 45 W USB PD     /     2 × 7.5 W BC1.2 CDP     /     SD UHS-I',24,38,2.4)+rule(24,46,370)
    details=[
        ('J100     /     TPS26630     /     LMR51450','24 V input, 5 V distribution, 3.3 V I/O, 1.2 V core and dual CDP switches'),
        ('U200     /     U250','Two tiers, 25 MHz clocks, configuration straps and AC coupling'),
        ('U300     /     J300','GL3224-OIY04, switched supply, card detection and bus protection'),
        ('J400     /     U400','Data only, fixed UFP, HD3SS3220 and buffered host detection'),
        ('J500     /     J510     /     J520     /     J530','Two reversible USB-C links and two USB-A links with ESD arrays'),
        ('U600     /     U601     /     Q600','45 W source, UCPD2, converter 0x74, port protection 0x34'),
        ('U700     /     U701     /     Q700','45 W source, UCPD1, converter 0x75, port protection 0x35'),
        ('U800     /     J800     /     D800–D808','STM32G0B1, SWD, nine indicators and two management buses')]
    for j,name in enumerate(pages[1:],1):
        x=24+192*((j-1)%2);y=63+42*((j-1)//2)
        a+=f'''(sheet (at {pt(x,y)}) (size 177.8 25.4) (stroke (width 0.4) (type solid) (color 28 90 110 1)) (fill (color 230 245 246 1)) (uuid "{uid(name)}")
        {prop("Sheetname",f"{j+1:02}  /  "+titles[j],x,y-2.54,h=1.9,align="left")}
        {prop("Sheetfile",name+".kicad_sch",x,y+28.0,True)}
        (instances (project "Orbit" (path "/{uid('root')}" (page "{j+1}")))))\n'''
        a+=text(details[j-1][0],x+6.35,y+8.89,2,True)+text(details[j-1][1],x+6.35,y+17.78,1.55)
    a+=text('J400    →    U400    →    U200    →    C1   /   SD   /   U250    →    A1   /   A2   /   C2',24,233,2.1,True)
    a+=text('J100    →    Q100 + U100    →    VIN    →    U600 + U700 and U101    →    logic rails + USB-A switches',24,243,1.7)
    a+=text('Controller firmware is required for PD and hub management. See the engineering report before fabrication.',24,254,1.6)
    a+='(sheet_instances (path "/" (page "1"))))'
    Path('Orbit.kicad_sch').write_text(a)
root()
lib=''.join(makepage(j) for j in range(1,9))
Path('Orbit.kicad_sym').write_text('(kicad_symbol_lib (version 20231120) (generator "kicad_symbol_editor")'+lib.replace('(symbol "Orbit:','(symbol "')+')')
Path('sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Orbit")(type "KiCad")(uri "${KIPRJMOD}/Orbit.kicad_sym")(options "")(descr "Orbit circuit symbols")))')
