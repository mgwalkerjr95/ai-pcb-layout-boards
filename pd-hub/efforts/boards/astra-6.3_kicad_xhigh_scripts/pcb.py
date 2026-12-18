from visual import *
import fnmatch
def loadtracks(fn):
 for l in open(fn):
  k,n,*p=l.split()
  if k=='v':vfix.append((n,*map(float,p)))
  else:fix.append((n,int(p[0]),*map(float,p[1:])))
def writepcb():
 nets={n:i+1 for i,n in enumerate(bynet)}
 for o in parts.values():
  for t in o.ps:
   if t.i and t.n=='-':
    t.n=f'unconnected-({o.r}-{t.name}-Pad{t.i})'
    nets[t.n]=len(nets)+1
 layer=['F.Cu','B.Cu','In1.Cu','In2.Cu']
 def net(n):return f'(net {nets[n]} "{n}")' if n!='-' else ''
 b=['''(kicad_pcb (version 20240108) (generator "pcbnew")
 (general (thickness 1.6)) (paper "A4")
 (title_block (title "ATLAS   /   USB 3.2 Gen 1  +  dual 45W PD") (rev "A0"))
 (layers (0 "F.Cu" signal)(1 "In1.Cu" power "GND and VBUS")(2 "In2.Cu" power "Power and return")(31 "B.Cu" signal)
 (34 "B.Paste" user "B.Paste")(35 "F.Paste" user "F.Paste")(36 "B.SilkS" user "B.Silkscreen")(37 "F.SilkS" user "F.Silkscreen")
 (38 "B.Mask" user)(39 "F.Mask" user)(44 "Edge.Cuts" user)(46 "B.CrtYd" user "B.Courtyard")(47 "F.CrtYd" user "F.Courtyard")
 (48 "B.Fab" user)(49 "F.Fab" user))
 (setup (stackup
 (layer "F.SilkS" (type "Top Silk Screen")(color "White"))
 (layer "F.Paste" (type "Top Solder Paste"))
 (layer "F.Mask" (type "Top Solder Mask")(color "Blue")(thickness 0.01))
 (layer "F.Cu" (type "copper") (thickness 0.035))
 (layer "dielectric 1" (type "prepreg")(thickness 0.2104)(material "7628")(epsilon_r 4.5)(loss_tangent 0.02))
 (layer "In1.Cu" (type "copper")(thickness 0.0152))
 (layer "dielectric 2" (type "core")(thickness 1.065)(material "FR4")(epsilon_r 4.5)(loss_tangent 0.02))
 (layer "In2.Cu" (type "copper")(thickness 0.0152))
 (layer "dielectric 3" (type "prepreg")(thickness 0.2104)(material "7628")(epsilon_r 4.5)(loss_tangent 0.02))
 (layer "B.Cu" (type "copper")(thickness 0.035))
 (layer "B.Mask" (type "Bottom Solder Mask")(color "Blue")(thickness 0.01))
 (layer "B.Paste" (type "Bottom Solder Paste"))
 (layer "B.SilkS" (type "Bottom Silk Screen")(color "White"))
 (copper_finish "ENIG")(dielectric_constraints yes))
 (pad_to_mask_clearance 0))
 (net 0 "")
 (gr_rect (start 50 45)(end 150 125)(stroke (width 0.05)(type solid))(fill none)(layer "Edge.Cuts"))''']
 for n in nets:b.append(net(n))
 for o in parts.values():
  r=o.r;a=o.a;f='FB'[o.z];atr='through_hole' if any(p.d and p.i for p in o.ps) else 'smd'
  def fp(lib=False):
   ff='F' if lib else f
   ang=0 if lib else a
   title=o.fp if lib else 'Atlas:'+o.fp
   pose='(version 20240108)(generator "pcbnew")' if lib else ''
   at='' if lib else f'(uuid "{uid("foot"+r)}")(at {o.x+50} {o.y+45} {a})(path "{ns(o)}")'
   fields=''
   for fld,value,h in [('Reference','REF**' if lib else r,0),('Value',o.fp if lib else o.v,1.1)]+([] if lib else [('MPN',o.mpn,2.1),('LCSC',o.lc,3.1)]):
    fields+=f'(property "{fld}" "{value}" (at 0 {h} {ang})(layer "{ff}.Fab") '+('(hide yes)' if h else '')+'(effects (font (size 0.62 0.62)(thickness 0.1))'+('(justify mirror)' if ff=='B' else '')+'))'
   s=f'(footprint "{title}" {pose}(layer "{ff}.Cu"){at}{fields}(attr {atr})\n'
   w,h,*offset=o.body;cx,cy=offset or (0,0)
   for lay,d in [('Fab',-.04),('CrtYd',.035)]:
    s+=f'(fp_rect (start {cx-w/2-d:.4f} {cy-h/2-d:.4f})(end {cx+w/2+d:.4f} {cy+h/2+d:.4f})(stroke(width 0.05)(type solid))(fill none)(layer "{ff}.{lay}"))\n'
   for p,(i,u,v,w,h,d) in zip(o.ps,o.geom):
    sh='rect';dr=''
    if d:
     pk='thru_hole' if i else 'np_thru_hole';sh='circle' if w==h else 'oval'
     dr=f'(drill {d})' if not isinstance(d,tuple) else f'(drill oval {d[0]} {d[1]})';layers='"*.Cu" "*.Mask"'
     if i=='1' and r=='J8':sh='rect'
    else:
     pk='smd';layers=f'"{ff}.Cu" "{ff}.Paste" "{ff}.Mask"'
     if min(w,h)>.75 and max(w,h)>1.7 and r.startswith('U'):
      dr='(solder_paste_margin_ratio -0.10)'
     if i in ('57','33','19','13') and r in ('U5','U6','U7','U12','U15','U1') and i==o.geom[-1][0]:
      layers=f'"{ff}.Cu" "{ff}.Mask"';dr=''
      nx=3 if w>4 else 2 if w>1.9 else 1
      ny=3 if h>4 else 2
      for ix in range(nx):
       for iy in range(ny):
        tu=w*(ix-(nx-1)/2)/nx;tv=h*(iy-(ny-1)/2)/ny
        s+=f'(pad "" smd rect (at {tu:.4f} {tv:.4f} {ang})(size {w*.8/nx:.4f} {h*.8/ny:.4f})(layers "{ff}.Paste"))\n'
    nv=net(p.n) if not lib else ''
    if not lib and o.z:v=-v
    s+=f'(pad "{i}" {pk} {sh} (at {u:.5f} {v:.5f} {ang})(size {w} {h}){dr}(layers {layers}){nv})\n'
   if o.r[0]!='H':s+='(model "${KIPRJMOD}/Bodies.3dshapes/'+model(o)+'.wrl"(offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0)))'
   return s+')' 
  b.append(fp());(out/'Atlas.pretty'/f'{o.fp}.kicad_mod').write_text(fp(True))
 for n,z,w,x,y,X,Y in fix:
  b.append(f'(segment(start {x+50:.6f} {y+45:.6f})(end {X+50:.6f} {Y+45:.6f})(width {w})(layer "{layer[z]}")(net {nets[n]}))')
 for n,x,y,w in vfix:
  b.append(f'(via(at {x+50:.6f} {y+45:.6f})(size {w})(drill 0.2)(layers "F.Cu" "B.Cu")(net {nets[n]}))')
 for z in [2,3]:
  b.append(f'(zone (net {nets[G]})(net_name "GND")(layer "{layer[z]}")(hatch edge 0.5)(connect_pads yes(clearance 0.17))(min_thickness 0.15)(fill yes(thermal_gap 0.25)(thermal_bridge_width 0.3))(polygon(pts(xy 50 45)(xy 150 45)(xy 150 125)(xy 50 125))))')
 artwork(b)
 for x,y,t,sz,a,z in silk:b.append(f'(gr_text "{t}"(at {x+50} {y+45} {a})(layer "{"FB"[z]}.SilkS")(effects(font(size {sz} {sz})(thickness 0.15))'+('(justify mirror)' if z else '')+'))')
 (out/'Atlas.kicad_pcb').write_text('\n'.join(b)+')')
 (out/'fp-lib-table').write_text('(fp_lib_table\n (version 7)\n (lib (name "Atlas")(type "KiCad")(uri "${KIPRJMOD}/Atlas.pretty")(options "")(descr "Local library")))\n')
 classes=[dict(name='Default',clearance=.1,track_width=.15,via_diameter=.45,via_drill=.2,diff_pair_width=.246,diff_pair_gap=.154,diff_pair_via_gap=.25)]
 classes.append({**classes[0],'name':'USB90','track_width':.246})
 pro=dict(meta=dict(filename='Atlas.kicad_pro',version=1),board=dict(design_settings=dict(rules=dict(min_text_height=1.0,min_text_thickness=.15,silk_clearance=.15,min_silk_clearance=.15,min_clearance=.1,min_copper_edge_clearance=.25,min_hole_clearance=.2,min_hole_to_hole=.25,min_track_width=.1,min_via_diameter=.4,min_via_annular_width=.1,min_through_hole_diameter=.2),track_widths=[0,.1,.15,.19,.246,.3,.5,.8,1,1.5,2])),net_settings=dict(classes=classes,meta=dict(version=3),netclass_patterns=[dict(netclass='USB90',pattern='*_'+k) for k in 'PN']))
 (out/'Atlas.kicad_pro').write_text(json.dumps(pro,indent=2))
if __name__=='__main__':
 loadtracks('solution')
 from tweaks import rework;rework()
 writepcb()
