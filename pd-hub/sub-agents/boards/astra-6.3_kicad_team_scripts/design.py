from dataclasses import dataclass
from pathlib import Path
import math, re
lib=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints')
parts={}
@dataclass
class Custom:
    name:str
    pads:list
    box:tuple
def custom(name,pads,box):
    return Custom(name,list(pads),box)
def mapping(pins):
    if not isinstance(pins,dict): pins=dict(enumerate(pins,1))
    return {str(k):v for k,v in pins.items()}
@dataclass
class Part:
    ref:str
    value:str
    fp:object
    x:float
    y:float
    pins:dict
    rot:float
    side:str
    mpn:str
    lcsc:str
    desc:str
    url:str
    names:dict
    @property
    def footprint(self):
        return 'Orbit:'+(self.fp.split(':')[1] if isinstance(self.fp,str) else self.fp.name)
def part(ref,value,fp,x,y,pins,rot=0,side='F',mpn='',lcsc='',desc='',url='',names={}):
    assert ref not in parts,ref
    assert side in 'FB' and rot%90==0,ref
    if isinstance(fp,str):
        l,n=fp.split(':')
        assert (lib/(l+'.pretty')/(n+'.kicad_mod')).exists(),fp
    p=Part(ref,str(value),fp,x,y,mapping(pins),rot,side,mpn,lcsc,desc,url,mapping(names))
    parts[ref]=p
    return p
def passive(ref,value,size,x,y,a,b,rot=0,side='F',mpn='',lcsc='',desc='',url=''):
    size=str(size)
    m={'0201':'0603','0402':'1005','0603':'1608','0805':'2012','1206':'3216','1210':'3225','1812':'4532','2512':'6332'}[size]
    k='LED' if ref[0]=='D' else 'L' if ref.startswith('FB') else ref[0]
    name={'R':'Resistor','C':'Capacitor','L':'Inductor','LED':'LED'}[k]
    fp=f'{name}_SMD:{k}_{size}_{m}Metric'
    return part(ref,value,fp,x,y,[a,b],rot,side,mpn,lcsc,desc,url,['K','A'] if k=='LED' else ['1','2'])
