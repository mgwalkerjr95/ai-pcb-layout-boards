from finish import *
def add(t):b.append(t)
for key,t in libs.items():Path('../Kestrel.pretty/'+key+'.kicad_mod').write_text(t)
Path('../fp-lib-table').write_text('(fp_lib_table\n (version 7)\n (lib (name "Kestrel")(type "KiCad")(uri "${KIPRJMOD}/Kestrel.pretty")(options "")(descr "Kestrel local land patterns")))')
pro=json.load(open(d+'template/kicad.kicad_pro'))
pro['meta']['filename']='Kestrel.kicad_pro'
pro['board']['design_settings'].update({'rules':{'min_clearance':0.1,'min_track_width':0.1,'min_via_diameter':0.45,'min_through_hole_diameter':0.2,'min_via_annular_width':0.1,'min_hole_clearance':0.18,'min_hole_to_hole':0.25,'min_copper_edge_clearance':0.3,'min_silk_clearance':0.1,'min_silk_text_height':0.65,'min_silk_text_thickness':0.1},'track_widths':[0,.125,.16,.2,.255,.27,.55,1.0],'via_dimensions':[{'diameter':0,'drill':0},{'diameter':.45,'drill':.2}]})
pro['net_settings']={'classes':[{'name':'Default','clearance':.1,'track_width':.16,'via_diameter':.45,'via_drill':.2,'diff_pair_gap':.2,'diff_pair_width':.255,'microvia_diameter':.3,'microvia_drill':.1,'bus_width':12,'wire_width':6}], 'meta':{'version':3},'netclass_patterns':[]}
settings=pro['net_settings']
for label,width,gap,pattern in [('USB Gen2',.29,.21,('TX1','TX2','RX1','RX2')),('PCIe Gen3',.31,.19,('PRX','PTX')),('Clock',.25,.25,('REF_',)),('USB2',.19,.18,('USB_',)),('Supply',.55,.2,('VBUS','+5V_SW','+3V3','+1V0'))]:
 settings['classes'].append(dict(settings['classes'][0],name=label,track_width=width,diff_pair_width=width,diff_pair_gap=gap))
 for name in nets:
  if name.startswith(pattern):settings['netclass_patterns'].append(dict(netclass=label,pattern=name))
Path('../Kestrel.kicad_pro').write_text(json.dumps(pro,indent=2))
add('''(kicad_pcb (version 20241229)(generator "pcbnew")(general (thickness 1.5862))(paper "A4")
(title_block(title "KESTREL   /   USB-C to NVMe")(rev "A1")(date "2026-12-16")(comment 1 "JLC04161H-7628  |  110 x 28 mm  |  PROTOTYPE"))
(layers (0 "F.Cu" signal)(4 "In1.Cu" power)(6 "In2.Cu" power)(2 "B.Cu" signal)
(13 "F.Paste" user "F.Paste")(11 "B.Paste" user "B.Paste")
(5 "F.SilkS" user "F.Silkscreen")(7 "B.SilkS" user "B.Silkscreen")
(1 "F.Mask" user)(3 "B.Mask" user)(17 "Cmts.User" user "User.Comments")(19 "Dwgs.User" user "User.Drawings")
(25 "Edge.Cuts" user)(31 "F.CrtYd" user "F.Courtyard")(29 "B.CrtYd" user "B.Courtyard")(35 "F.Fab" user)(33 "B.Fab" user))
(setup(stackup
(layer "F.SilkS"(type "Top Silk Screen"))
(layer "F.Paste"(type "Top Solder Paste"))
(layer "F.Mask"(type "Top Solder Mask")(thickness 0.01))
(layer "F.Cu"(type "copper")(thickness 0.035))
(layer "dielectric 1"(type "prepreg")(thickness 0.2104)(material "FR4 7628")(epsilon_r 4.6)(loss_tangent 0.016))
(layer "In1.Cu"(type "copper")(thickness 0.0152))
(layer "dielectric 2"(type "core")(thickness 1.065)(material "FR4")(epsilon_r 4.6)(loss_tangent 0.016))
(layer "In2.Cu"(type "copper")(thickness 0.0152))
(layer "dielectric 3"(type "prepreg")(thickness 0.2104)(material "FR4 7628")(epsilon_r 4.6)(loss_tangent 0.016))
(layer "B.Cu"(type "copper")(thickness 0.035))
(layer "B.Mask"(type "Bottom Solder Mask")(thickness 0.01))
(layer "B.Paste"(type "Bottom Solder Paste"))
(layer "B.SilkS"(type "Bottom Silk Screen"))
(copper_finish "ENIG")(dielectric_constraints yes))
(pad_to_mask_clearance 0)(solder_mask_min_width 0.08))
(net 0 "")''')
for n in nets:add(net(n))
b.extend(fpstr)
def stroke(w):return f'(stroke(width {w})(type solid))'
def line(layer,w,*ps):
 for a,c in zip(ps,ps[1:]):add(f'(gr_line(start {pt(*a)})(end {pt(*c)}){stroke(w)}(layer "{layer}"))')
E='Edge.Cuts'
for a,c in [((1.5,0),(108.5,0)),((110,1.5),(110,26.5)),((108.5,28),(1.5,28)),((0,26.5),(0,1.5))]:line(E,.05,a,c)
for x,y,u,v in [(108.5,1.5,1,-1),(108.5,26.5,1,1),(1.5,26.5,-1,1),(1.5,1.5,-1,-1)]:
 add(f'(gr_arc(start {pt(x+1.5*u,y)})(mid {pt(x+1.06066*u,y+1.06066*v)})(end {pt(x,y+1.5*v)}){stroke(.05)}(layer "{E}"))')
def label(s,x,y,h,w=0,z=0,bold=False):
 h=max(.8,h)
 add(f'(gr_text "{s}"(at {pt(x,y)})(layer "{"B" if z else "F"}.SilkS")(effects(font(size {h} {h})(thickness {w or round(h*.16,3)}){"(bold yes)" if bold else ""}){"(justify mirror)" if z else ""}))')
F='F.SilkS';B='B.SilkS'
for layer in (F,B):
 for y in [2.95,25.05]:
  line(layer,.15,(37,y),(99,y),(101,y+(1.95 if y<14 else -1.95)),(105.5,y+(1.95 if y<14 else -1.95)))
  for x in (38,39,40,41,42):line(layer,.31,(x,y-.42),(x+.43,y+.42))
for z in [0,1]:
 def sx(x):return 139-x if z else x
 layer=B if z else F
 for ps in [[(45,9),(50,10.2),(53,13.75),(55,12.65),(57,13.25),(55,13.6),(51,17.7),(51.6,15.05),(45,9)],[(46.8,11.95),(50.5,15.48),(49.5,15.35),(47.8,14.25)],[(53,12.6),(55.7,10.15),(59.6,9),(56.55,12.08)]]:
  line(layer,.32,*[(sx(x),y) for x,y in ps])
 label('K E S T R E L',sx(74),12.45,2.15,.37,z,True)
 label('USB-C   /   10 Gb/s    +    NVMe   /   x2',sx(69),18.95,.94,.16,z)
 line(layer,.18,(sx(60),15.9),(sx(88),15.9))
 label('M.2   2280' if not z else 'REV   A1',sx(94),13.1,.86,.15,z)
 label('KEY   M' if not z else '5 V   3 A',sx(94),15.2,.8,.14,z)
label('J1   USB-C',4.8,1.3,.79)
label('U1   JMS583',15.8,26.18,.78)
label('J2',26.75,1.32,.85)
label('5V   3A',4.5,3.05,.85)
label('U3',3.75,8.04,.75)
label('L2',11.4,2,.75)
label('Y1',17.9,1.44,.75)
label("U4",3.8,3.25,.8,0,1)
label('U2',20.4,1.45,.77,0,1)
label('L1',26.2,3.8,.77,0,1)
label('3V3   /   3 A TOTAL',25,24.5,.9,0,1)
label('2280',106.4,9.35,.78)
def short(n):return f"(net {nets[n]})"
for n,z,w,x,y,X,Y in lines:add(f'(segment(start {pt(x,y)})(end {pt(X,Y)})(width {w})(layer "{"B" if z else "F"}.Cu"){short(n)})')
for x in range(36,109,6):
 for y in [1.2,26.8]:via(G,x,y)
for x in [36,108.8]:
 for y in [6.8,10.2,17.8,21.2]:via(G,x,y)
for x in (50,66,82,98):via(G,x,14)
for n,x,y,w,dr in vias:add(f'(via(at {pt(x,y)})(size {w})(drill {dr})(layers "F.Cu" "B.Cu"){short(n)})')
def zone(n,l,p,pr=1,cl=.145):
 add(f'''(zone {short(n)}(net_name "{n}")(layer "{l}")(hatch edge .5)(priority {pr})(connect_pads yes(clearance {cl}))(min_thickness .13)
 (fill yes(thermal_gap .3)(thermal_bridge_width .3))(polygon(pts {' '.join('(xy '+pt(*a)+')' for a in p)})))''')
allboard=[(0,0),(110,0),(110,28),(0,28)]
zone(G,'In1.Cu',allboard)
zone(V,'In2.Cu',allboard)
zone(U,'In2.Cu',[(0,0),(24,0),(24,7.45),(20,7.45),(20,3.35),(6,3.35),(6,16.5),(4.7,16.5),(4.7,8),(3.75,8),(3.75,4),(0,4)],4)
zone('VBUS','In2.Cu',[(0,4),(3.75,4),(3.75,8),(4.7,8),(4.7,16.5),(5.55,16.5),(5.55,20.05),(6.93,20.05),(6.93,23.16),(5.55,23.16),(5.55,28),(0,28)],4)
zone(T,'In2.Cu',[(12,5.32),(15.23,5.32),(15.23,9.48),(18.12,9.48),(18.12,17.33),(11,17.33),(11,9.48),(12,9.48)],3)
zone(G,'In2.Cu',[(5.72,17.52),(18.75,17.52),(18.75,28),(5.72,28)],2)
for l in ['F.Cu','B.Cu']:zone(G,l,[(35,0),(110,0),(110,28),(35,28)],1,.25)
add(')')
Path('../Kestrel.kicad_pcb').write_text('\n'.join(b))
print(len(lines),'segments',len(vias),'vias')
