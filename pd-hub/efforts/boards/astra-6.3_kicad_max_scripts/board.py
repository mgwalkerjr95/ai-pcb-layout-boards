from routes import *
import pathlib
P=pathlib.Path('Quay');P.mkdir(exist_ok=True);(P/'Quay.pretty').mkdir(exist_ok=True)
def at(x,y):return xy(x+95,y+60)
def q(t):return json.dumps(str(t),ensure_ascii=False)
def eff(h=.75,mir=False,w=None):return f'(effects (font (size {h} {h}) (thickness {w or fmt(h*.155)}))'+(' (justify mirror)' if mir else '')+')'
def fl(x,y,X,Y,layer,width=.12):return f'(fp_line (start {xy(x,y)}) (end {xy(X,Y)}) (stroke (width {width})(type default))(layer "{layer}"))'
def rect(x,y,X,Y,l,w=.1):return f'(fp_rect (start {xy(x,y)}) (end {xy(X,Y)}) (stroke(width {w})(type default))(fill none)(layer "{l}"))'
def schematicPath(ref,stage):return '/'+uid('page'+str(stage))+'/'+uid(ref)
def custom(a):
 ref=a['ref'];p=a['pads']
 w,h=a['body'] or (1,1)
 ax,ay=0,0
 if ref=='J1':ay=6.5
 if ref in ('J3','J4'):ay=4.625
 if ref=='J7':w=28;h=30.5
 if ref in ('J2','J5','J6'):ay=.27;h=8.47
 if ref.startswith('L'):w=h=7.6 if w>5 else 4.3
 if a['fp']=='AL8':w=h=8.4
 if a['fp']=='SOT-23':w=1.6
 if ref=='F1':w=6.1;h=2.69
 return ax,ay,w,h
def fp(a,library=False):
 r=a['r'] if not library else 0;ref=a['ref'];b=a['b'] if not library else 0;ly='B' if b else 'F'
 name=a['fp'];fab=ly+'.Fab'; silk=ly+'.SilkS'
 spec=f'(version 20240108) (generator "Quay")' if library else ''
 s=f'(footprint "{name if library else "Quay:"+name}" {spec} (layer "{ly}.Cu")\n'
 if not library:s+=f'(uuid "{uid("pcb"+ref)}")(at {at(a["x"],a["y"])} {r})'
 ax,ay,w,h=custom(a)
 if library and a['b']:ay=-ay
 value=name if library else a['val'];pos=xy(ax,ay)
 s+=f'(property "Reference" "{ref if not library else "REF**"}" (at {pos} {r}) (layer "{fab}") {eff(max(.32,min(.77,round(w/4.6,2),round(h*.76,2))),b)})'
 s+=f'(property "Value" "{value}" (at {xy(ax,ay+h/2+1)} {r})(layer "{fab}")(hide yes){eff(.62,b)})'
 if not library:
  for key,txt in [('MPN',a['mpn']),('LCSC',a['lid'])]:
   s+=f'(property "{key}" "{txt}" (at 0 0 {r})(layer "{fab}")(hide yes){eff(.65,b)})'
 if not library:s+=f'(path "{schematicPath(ref,a["stage"])}")'
 th=any(p['d'] for p in a['pads']);mount=ref[0]=='H'
 s+=('(attr through_hole)' if not mount else '(attr through_hole exclude_from_pos_files exclude_from_bom)') if th else '(attr smd)'
 s+='\n'
 if not mount:
  s+=rect(ax-w/2,ay-h/2,ax+w/2,ay+h/2,fab,.08)
  if ref[0] in 'UQYDJ' or a['val'].endswith('+'):
   p=a['pads'][0];x=p['x'];y=-p['y'] if library and a['b'] else p['y']
   s+=fl(x-.18,y,x+.18,y,fab,.15)
 if mount:s+=f'(fp_circle (center 0 0)(end 3.1 0)(stroke (width .14)(type default))(fill none)(layer "{silk}"))'
 # footprint assembly envelope
 if not mount:
  left,right,top,bot=ax-w/2,ax+w/2,ay-h/2,ay+h/2
  for pad in a['pads']:
   u,v=pad['x'],pad['y']*(-1 if library and a['b'] else 1)
   left=min(left,u-pad['w']/2);right=max(right,u+pad['w']/2);top=min(top,v-pad['h']/2);bot=max(bot,v+pad['h']/2)
  s+=rect(left-.05,top-.05,right+.05,bot+.05,ly+'.CrtYd',.05)
 for i,p in enumerate(a['pads']):
  d=p['d'];num=p['num'];n=p['n'];x=p['x'];y=-p['y'] if library and a['b'] else p['y'];ww=p['w'];hh=p['h']
  k='smd' if not d else 'thru_hole' if num else 'np_thru_hole'
  sh=p['s'];extra=''
  if sh=='roundrect':extra='(roundrect_rratio .15)'
  if d:extra+=' (drill '+(fmt(d[0]) if d[0]==d[1] else 'oval '+xy(*d))+')'
  if not library:
   if n=='-' and num:n=ncname(p)
   if n!='-':extra+=f' (net {nets[n]} "{n}")'
   if num:extra+=f' (pinfunction "{p["name"]}")(pintype "{etype(p)}")'
  metal=f'"{ly}.Cu" "{ly}.Paste" "{ly}.Mask"' if not d else '"*.Cu" "*.Mask"'
  if 'pst' in p:
   metal=f'"{ly}.Cu" "{ly}.Mask"'
   w1,h1=(ww-.02,p['pst'])if ww>hh else (p['pst'],hh-.02)
   s+=f'(pad "" smd oval (at {xy(x,y)} {r})(size {xy(w1,h1)})(layers "{ly}.Paste"))\n'
  if not d and (min(ww,hh)>=1 and a['ref'][0]=='U' and p['n']==G or min(ww,hh)>3.7):
   metal=f'"{ly}.Cu" "{ly}.Mask"'
   nx,ny=math.ceil(ww/1.55),math.ceil(hh/1.55)
   for m in range(nx):
    for j in range(ny):
     s+=f'(pad "" smd rect (at {xy(x+ww*((m+.5)/nx-.5),y+hh*((j+.5)/ny-.5))} {r})(size {xy(.82*ww/nx,.82*hh/ny)})(layers "{ly}.Paste"))\n'
  s+=f'(pad "{num}" {k} {sh} (at {xy(x,y)} {r})(size {xy(ww,hh)}){extra}(layers {metal}))\n'
 return s+')\n'
def etype(p):
 if p['n']=='-':return 'passive'
 r=p['ref'];nm=p['name']
 if r[0]!='U':return 'passive'
 if nm in ['TX+','TX-','UP_TX+','UP_TX-'] or nm.startswith('TX') and nm[-1] in '+-':
  if r in ['U1','U2','U5']:return 'output'
 if nm.startswith('RX') or 'UP_RX' in nm:
  if r in ['U1','U2','U5']:return 'input'
 if nm in ['XO','IANA','GATE','Y']:return 'output'
 if nm in ['EN','OEn','SEL','VBUSc','ISENSE','ISP','ISN','FB','MODE','ADDR','PORT','VBUS_DET','RESET_N','XI','CC_ENn','MUX_ENn','CFG_BC','CFG_NR','EXTVCC','DITH','FSW','RTERM','RBIAS','EN1','EN2','A']:return 'input'
 if nm in ['SDA','SCL','DAT_SM','CLK_SM'] or nm.startswith(('D+','D-','UP_D','SD_D','CC','CTL','PA','PB','PC','PD','PF')):return 'bidirectional'
 if nm in ['FLGn','INTn','FLT1','FLT2','OCn','DIR']:return 'open_collector'
 return 'passive'
nets=dict((n,i+1) for i,n in enumerate(sorted(npads)))
def ncname(p):return f'unconnected-({p["ref"]}-{p["name"]}-Pad{p["num"]})'
for pp in pa.values():
 if pp['n']=='-' and pp['num']:nets[ncname(pp)]=len(nets)+1
layers=['F.Cu','B.Cu','In1.Cu','In2.Cu']
def board():
 s='''(kicad_pcb (version 20240108) (generator "Quay")
 (general (thickness 1.6))(paper "A4")
 (title_block(title "QUAY   /   USB 3.2 Gen 1 + dual PD")(rev "A")(company "Engineering prototype")(comment 1 "JLC04161H-7628  |  90 ohm differential"))
 (layers (0 "F.Cu" signal)(1 "In1.Cu" power)(2 "In2.Cu" power)(31 "B.Cu" signal)
 (32 "B.Adhes" user "B.Adhesive")(33 "F.Adhes" user "F.Adhesive")(34 "B.Paste" user)(35 "F.Paste" user)(36 "B.SilkS" user "B.Silkscreen")(37 "F.SilkS" user "F.Silkscreen")(38 "B.Mask" user)(39 "F.Mask" user)(44 "Edge.Cuts" user)(46 "B.CrtYd" user "B.Courtyard")(47 "F.CrtYd" user "F.Courtyard")(48 "B.Fab" user)(49 "F.Fab" user))
 (setup (stackup
 (layer "F.SilkS" (type "Top Silk Screen"))
 (layer "F.Paste" (type "Top Solder Paste"))
 (layer "F.Mask" (type "Top Solder Mask")(color "Black")(thickness 0.01)(epsilon_r 3.8)(loss_tangent 0.03))
 (layer "F.Cu" (type "copper")(thickness 0.035))
 (layer "dielectric 1" (type "prepreg")(thickness 0.2104)(material "FR4 7628")(epsilon_r 4.6)(loss_tangent 0.02))
 (layer "In1.Cu" (type "copper")(thickness 0.0152))
 (layer "dielectric 2" (type "core")(thickness 1.065)(material "FR4")(epsilon_r 4.5)(loss_tangent 0.02))
 (layer "In2.Cu" (type "copper")(thickness 0.0152))
 (layer "dielectric 3" (type "prepreg")(thickness 0.2104)(material "FR4 7628")(epsilon_r 4.6)(loss_tangent 0.02))
 (layer "B.Cu" (type "copper")(thickness 0.035))
 (layer "B.Mask" (type "Bottom Solder Mask")(color "Black")(thickness 0.01)(epsilon_r 3.8)(loss_tangent 0.03))
 (layer "B.Paste" (type "Bottom Solder Paste"))
 (layer "B.SilkS" (type "Bottom Silk Screen"))
 (copper_finish "ENIG")(dielectric_constraints yes))
 (capping yes)(filling yes)(pad_to_mask_clearance 0)(solder_mask_min_width 0.10)(aux_axis_origin 95 140)(grid_origin 95 60))
 (net 0 "")
 (gr_rect (start 95 60)(end 195 140)(stroke(width .05)(type default))(fill none)(layer "Edge.Cuts"))
'''
 for n,id in nets.items():s+=f'(net {id} "{n}")\n'
 for a in parts.values():
  s+=fp(a);(P/'Quay.pretty'/(a['fp']+'.kicad_mod')).write_text(fp(a,True))
 for n,l,w,x,y,X,Y in tracks:s+=f'(segment(start {at(x,y)})(end {at(X,Y)})(width {fmt(w)})(layer "{layers[l]}")(net {nets[n]}))\n'
 for n,x,y,w,d in vias:s+=f'(via(capping yes)(filling yes)(at {at(x,y)})(size {fmt(w)})(drill {fmt(d)})(layers "F.Cu" "B.Cu")(net {nets[n]}))\n'
 for n,l,pri,pts in zones:
  aa=''.join(f'(xy {at(*u)})' for u in pts)
  s+=f'(zone (net {nets[n]})(net_name "{n}")(layer "{layers[l]}")(hatch edge 0.5)(priority {pri})(connect_pads yes (clearance .13))(min_thickness .11)(fill yes (thermal_gap .28)(thermal_bridge_width .32))(polygon(pts {aa})))\n'
 s+='\n'.join(graphics)+'\n'
 for t,x,y,sz,r,b in texts:
  s+=f'(gr_text "{t}" (at {at(x,y)} {r})(layer "{"B" if b else "F"}.SilkS"){eff(sz,b)})\n'
 (P/'Quay.kicad_pcb').write_text(s+')\n')
 (P/'fp-lib-table').write_text('(fp_lib_table\n (version 7)\n (lib (name "Quay")(type "KiCad")(uri "${KIPRJMOD}/Quay.pretty")(options "")(descr "Quay local land patterns")))\n')
 settings={'rules':{'min_clearance':.1,'min_track_width':.1,'min_via_diameter':.35,'min_via_annular_width':.1,'min_through_hole_diameter':.15,'min_hole_clearance':.2,'min_hole_to_hole':.2,'min_copper_edge_clearance':.3,'min_silk_clearance':.12,'min_text_height':.65,'min_text_thickness':.1,'min_connection':.09,'solder_mask_to_copper_clearance':0.0},'track_widths':[0,.1,.15,.2,.25,.4,.6,1,1.5,2],'diff_pair_dimensions':[{'width':0,'gap':0,'via_gap':0},{'width':.245,'gap':.155,'via_gap':.15}]}
 classes=[dict(name=nm,clearance=.1,track_width=w,via_diameter=.42,via_drill=.2,diff_pair_width=.245,diff_pair_gap=.155,diff_pair_via_gap=.15)for nm,w in [('Default',.15),('USB90',.25),('Power',.6)]]
 patterns=[{'netclass':'USB90','pattern':pat}for pat in ['*_P','*_N']]+[{'netclass':'Power','pattern':pat}for pat in ['VIN24','V5','V1V2','V3V3','*VB']]
 (P/'Quay.kicad_pro').write_text(json.dumps({'meta':{'filename':'Quay.kicad_pro','version':1},'board':{'design_settings':settings},'net_settings':{'classes':classes,'netclass_patterns':patterns,'meta':{'version':3}}},indent=2))
if __name__=='__main__':
 readrouting('work/result')
 exec(open('work/patch.py').read())
 exec(open('work/silk.py').read())
 board()
