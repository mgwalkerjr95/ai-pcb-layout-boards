"""KiCad python: dsn_export.py board.kicad_pcb out.dsn"""
import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
for t in b.GetTracks(): t.SetLocked(True)
print("dsn",pcbnew.ExportSpecctraDSN(b,sys.argv[2]))
