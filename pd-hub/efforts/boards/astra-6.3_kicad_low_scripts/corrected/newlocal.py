import pcbnew as p,os
b=p.LoadBoard('Hub/Hub.kicad_pcb')
for f in b.GetFootprints():
 if str(f.GetFPID().GetLibNickname())=='Hub':
  f.SetReference('REF**');f.SetPosition(p.VECTOR2I_MM(0,0));f.SetOrientationDegrees(0)
  for a in f.Pads():a.SetNetCode(0)
  p.PCB_IO_KICAD_SEXPR().FootprintSave(os.path.abspath('Hub/Hub.pretty'),f)
