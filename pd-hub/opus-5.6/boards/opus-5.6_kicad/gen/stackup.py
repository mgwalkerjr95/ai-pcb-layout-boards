"""Writes the JLC04161H-7628 stackup into the board file."""
import os,re
fn=os.path.dirname(os.path.abspath(__file__))+'/../hub/usb_pd_hub.kicad_pcb'; t=open(fn).read()
def di(n,ty,th,m,er): return f'\t\t\t(layer "{n}"\n\t\t\t\t(type "{ty}")\n\t\t\t\t(thickness {th})\n\t\t\t\t(material "{m}")\n\t\t\t\t(epsilon_r {er})\n\t\t\t\t(loss_tangent 0.02)\n\t\t\t)\n'
cu=lambda n,th: f'\t\t\t(layer "{n}"\n\t\t\t\t(type "copper")\n\t\t\t\t(thickness {th})\n\t\t\t)\n'
mk=lambda s: f'\t\t\t(layer "{s}.Mask"\n\t\t\t\t(type "{"Top" if s=="F" else "Bottom"} Solder Mask")\n\t\t\t\t(thickness 0.0152)\n\t\t\t\t(epsilon_r 3.8)\n\t\t\t)\n'
s='\t\t(stackup\n\t\t\t(layer "F.SilkS"\n\t\t\t\t(type "Top Silk Screen")\n\t\t\t)\n\t\t\t(layer "F.Paste"\n\t\t\t\t(type "Top Solder Paste")\n\t\t\t)\n'+mk('F')+cu('F.Cu',.035)+di('dielectric 1','prepreg',.2104,'7628 (JLC04161H-7628)',4.4)+cu('In1.Cu',.0152)+di('dielectric 2','core',1.065,'FR4 core',4.6)+cu('In2.Cu',.0152)+di('dielectric 3','prepreg',.2104,'7628 (JLC04161H-7628)',4.4)+cu('B.Cu',.035)+mk('B')+'\t\t\t(layer "B.Paste"\n\t\t\t\t(type "Bottom Solder Paste")\n\t\t\t)\n\t\t\t(layer "B.SilkS"\n\t\t\t\t(type "Bottom Silk Screen")\n\t\t\t)\n\t\t\t(copper_finish "ENIG")\n\t\t\t(dielectric_constraints yes)\n\t\t)\n'
if '(stackup' in t:
    i=t.index('\t\t(stackup'); j=t.index('\n\t\t)\n',i)+5; t=t[:i]+t[j:]
t=t.replace('\t(setup\n','\t(setup\n'+s,1); open(fn,'w').write(t); print('stackup',t.count('(stackup'))
