import csv,re,sys
from pathlib import Path
with open('checks/Copper-loss.csv','w',newline='')as f:
 c=csv.writer(f);c.writerow(['Net','Case current (A)','Copper loss (mW)','Modeled pad drop (mV), relative to driving pad'])
 for t in open('work/dcfinal'):
  m=re.fullmatch(r'(\S+) I (\S+) L (\S+) mW mV (.*)',t.strip())
  if m:c.writerow(m.groups())
s=Path('work/fe2.py').read_text().split('\n',1)[1].replace('er=4.4','er=4.6')
Path('checks/Impedance.py').write_text('''"""Odd-mode estimate for a uniform outer-layer pair. Run with Python, numpy and scipy.
Geometry is in micrometers. The printed columns give line width, gap, board Dk,
differential ohms and effective relative permittivity. No vias or connector models.
The antisymmetric center is held at 0 V. One volt is applied to one line.
Calculate the capacitance with vacuum and with dielectrics, then use twice Zodd.
"""\n'''+s)
Path('checks/Impedance.txt').write_text('Width_um   Gap_um   Dk   Zdiff_ohms   Effective_Dk\n'+Path('work/fe2log').read_text())
