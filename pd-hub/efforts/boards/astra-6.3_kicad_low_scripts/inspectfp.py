import pcbnew as p,glob
def fp(pattern):
 a=glob.glob('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/*.pretty/'+pattern+'.kicad_mod')[0]
 return p.FootprintLoad(*a[:-10].rsplit('/',1))
if __name__=='__main__':
 for name in ['USB_C*105450*','USB3_A*Wuerth*Recept*','USB3_A_Rec*','SD_Hiro*','BarrelJack*CUI*079*']:
  try:f=fp(name)
  except:continue
  print(name,[(i.GetNumber(),p.ToMM(i.GetPosition())) for i in f.Pads()])
  print(p.ToMM(f.GetBoundingBox(False,False).GetSize()))
