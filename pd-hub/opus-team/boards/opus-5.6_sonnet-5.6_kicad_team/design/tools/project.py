"""Writes the .kicad_pro: JLCPCB rules, net classes, assignments."""
import json,os
# 90 ohm pairs on L1/L4 over L2/L3 (0.2104 mm 7628, Er 4.4): 0.20 mm / 0.127 mm gap = 90.5 ohm (design/tools/impedance.py)
def cls(name,cl,tw,via,drill,dw=0.2,dg=0.127,prio=0,color="rgba(0, 0, 0, 0.000)"):
    return {"name":name,"clearance":cl,"track_width":tw,"via_diameter":via,"via_drill":drill,"diff_pair_width":dw,"diff_pair_gap":dg,"diff_pair_via_gap":0.25,"microvia_diameter":0.3,"microvia_drill":0.1,"bus_width":12,"wire_width":6,"line_style":0,"pcb_color":color,"schematic_color":"rgba(0, 0, 0, 0.000)","priority":prio,"tuning_profile":""}
CLASSES=[cls("Default",0.127,0.15,0.45,0.2,prio=2147483647),cls("USB_90R",0.127,0.2,0.45,0.2,prio=0),cls("Power",0.127,0.4,0.6,0.3,prio=1)]
PAT=[("*_SS*","USB_90R"),("*SSTX*","USB_90R"),("*SSRX*","USB_90R"),("*TX[0-9]_[PN]","USB_90R"),("*RX[0-9]_[PN]","USB_90R"),("*D_P","USB_90R"),("*D_N","USB_90R"),
 ("GND","Power"),("+24V","Power"),("+5V","Power"),("+3V3","Power"),("+1V2","Power"),("VPD?","Power"),("VBUS_C?","Power"),("VBUS_A?","Power"),("*/VBUS_A*","Power")]
def write(hw,name,sheets,ru):
    p=f"{hw}/{name}.kicad_pro"
    extra=[]
    f=os.path.dirname(hw)+"/design/netclasses.json"
    if os.path.exists(f): extra=[tuple(x) for x in json.load(open(f))]
    d={"meta":{"filename":name+".kicad_pro","version":3},
     "board":{"design_settings":{"rules":{"min_clearance":0.1,"min_connection":0.0,"min_copper_edge_clearance":0.3,"min_groove_width":0.0,"min_hole_clearance":0.2,"min_hole_to_hole":0.25,"min_microvia_diameter":0.2,"min_microvia_drill":0.1,"min_resolved_spokes":1,"min_silk_clearance":0.0,"min_text_height":0.8,"min_text_thickness":0.12,"min_through_hole_diameter":0.2,"min_track_width":0.127,"min_via_annular_width":0.1,"min_via_diameter":0.4,"solder_mask_to_copper_clearance":0.0,"use_height_for_length_calcs":True},
        "rule_severities":{"lib_footprint_issues":"warning","lib_footprint_mismatch":"warning","courtyards_overlap":"error","silk_overlap":"warning","silk_over_copper":"warning"}},
       "layer_pairs":[],"layer_presets":[],"viewports":[]},
     "boards":[],"cvpcb":{"equivalence_files":[]},
     "erc":{"meta":{"version":0},"rule_severities":{}},
     "libraries":{"pinned_footprint_libs":[],"pinned_symbol_libs":[]},
     "net_settings":{"classes":CLASSES,"meta":{"version":5},"net_colors":None,"netclass_assignments":None,"netclass_patterns":[{"netclass":c,"pattern":q} for q,c in PAT+extra]},
     "pcbnew":{"last_paths":{},"page_layout_descr_file":""},"schematic":{"legacy_lib_dir":"","legacy_lib_list":[]},
     "sheets":[[ru,"Root"]]+[[u,n] for u,n in sheets],"text_variables":{}}
    json.dump(d,open(p,"w"),indent=2)
