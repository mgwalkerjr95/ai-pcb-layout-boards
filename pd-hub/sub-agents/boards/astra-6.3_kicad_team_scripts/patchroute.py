from pathlib import Path
s=Path('warm17/route.txt').read_text().splitlines()
out=[]
for l in s:
    if l.startswith('C1_BIAS '):
        l='C1_BIAS 196,594,0,0 196,595,0,0 196,596,0,0 196,597,0,0 196,598,0,0 197,599,0,0 198,600,0,0 199,601,0,0 200,602,0,0 201,603,0,0 202,604,0,0 203,605,0,0 203,606,0,0 203,607,0,0'
    if l.startswith('GND 203,607,'):l=l.replace('203,607','188,607')
    out.append(l)
Path('route.txt').write_text('\n'.join(out)+'\n')
