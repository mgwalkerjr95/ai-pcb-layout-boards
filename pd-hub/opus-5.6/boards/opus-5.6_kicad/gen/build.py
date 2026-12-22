import sys,os,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import design as D
from schlib import *
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','hub'); os.makedirs(OUT,exist_ok=True)
for fn,s in D.SH.items():
    open(f'{OUT}/{fn}','w').write(s.render(D.PROJ))
open(f'{OUT}/hub.kicad_sym','w').write('(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor") (generator_version "9.0")\n'+'\n'.join(b[0].replace('@@','',1) for b in CUSTOM.values())+')\n')
open(f'{OUT}/sym-lib-table','w').write('(sym_lib_table (version 7) (lib (name "hub")(type "KiCad")(uri "${KIPRJMOD}/hub.kicad_sym")(options "")(descr "USB-C PD hub parts")))\n')
open(f'{OUT}/fp-lib-table','w').write('(fp_lib_table (version 7) (lib (name "hub")(type "KiCad")(uri "${KIPRJMOD}/hub.pretty")(options "")(descr "USB-C PD hub footprints")))\n')
if hasattr(D,'root'): open(f'{OUT}/{D.PROJ}.kicad_sch','w').write(D.root())

def cls(n,**k):
    d=dict(name=n,clearance=0.127,track_width=0.15,via_diameter=0.5,via_drill=0.3,microvia_diameter=0.3,microvia_drill=0.1,diff_pair_width=0.2,diff_pair_gap=0.12,diff_pair_via_gap=0.25,wire_width=6,bus_width=12,line_style=0,pcb_color='rgba(0, 0, 0, 0.000)',schematic_color='rgba(0, 0, 0, 0.000)',priority=2147483647); d.update(k); return d
pats=[]
for q in('*_TX*_P','*_TX*_N','*_RX*_P','*_RX*_N','*LINK_UP_*','*LINK_DN_*','*USB3*TXD*','*-TXP)','*-TXN)'): pats.append(dict(netclass='USB3_90R',pattern=q))
for q in('*_D_P','*_D_N','/HOST/D_*','/PD?/D_*','/USBA?/D_*'): pats.append(dict(netclass='USB2_90R',pattern=q))
for q in('+24V','+5V','+3V3','+1V2','*VIN_FUSED','*VPD*','*/VBUS','*SW_5V','*/SW1','*/SW2'): pats.append(dict(netclass='Power',pattern=q))
pro=dict(board=dict(design_settings=dict(defaults=dict(board_outline_line_width=0.1,copper_line_width=0.2,copper_text_size_h=1.0,copper_text_size_v=1.0,copper_text_thickness=0.15,silk_line_width=0.12,silk_text_size_h=0.8,silk_text_size_v=0.8,silk_text_thickness=0.12,other_line_width=0.1,zones=dict(min_clearance=0.15)),
  rules=dict(min_clearance=0.09,min_connection=0.1,min_copper_edge_clearance=0.2,min_hole_clearance=0.2,min_hole_to_hole=0.25,min_microvia_diameter=0.2,min_microvia_drill=0.1,min_resolved_spokes=1,min_silk_clearance=0.0,min_text_height=0.6,min_text_thickness=0.08,min_through_hole_diameter=0.2,min_track_width=0.1,min_via_annular_width=0.075,min_via_diameter=0.45,solder_mask_to_copper_clearance=0.0,use_height_for_length_calcs=True),
  track_widths=[0.0,0.15,0.2,0.3,0.5,1.0],via_dimensions=[dict(diameter=0.0,drill=0.0),dict(diameter=0.45,drill=0.2),dict(diameter=0.5,drill=0.3)],diff_pair_dimensions=[dict(gap=0.0,via_gap=0.0,width=0.0),dict(gap=0.12,via_gap=0.25,width=0.2)])),
  boards=[],cvpcb=dict(equivalence_files=[]),libraries=dict(pinned_footprint_libs=[],pinned_symbol_libs=[]),meta=dict(filename=D.PROJ+'.kicad_pro',version=3),
  net_settings=dict(classes=[cls('Default',via_diameter=0.45,via_drill=0.2),cls('USB3_90R',track_width=0.2,clearance=0.1,priority=0),cls('USB2_90R',track_width=0.2,priority=1),cls('Power',track_width=0.3,clearance=0.127,via_diameter=0.45,via_drill=0.2,priority=2)],meta=dict(version=4),net_colors=None,netclass_assignments=None,netclass_patterns=pats),
  schematic=dict(legacy_lib_dir='',legacy_lib_list=[]),sheets=[],text_variables={})
import json
open(f'{OUT}/{D.PROJ}.kicad_pro','w').write(json.dumps(pro,indent=2))
