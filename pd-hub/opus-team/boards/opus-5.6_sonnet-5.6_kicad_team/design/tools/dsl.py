"""Schematic description language. See design/SPEC.md. Units: 1.27 mm grid."""
POWER={"GND","+24V","+5V","+3V3","+1V2"}
GLOBALS=set("""VPD1 VPD2 VBUS_C1 VBUS_C2 VBUS_HOST I2C1_SCL I2C1_SDA I2C2_SCL I2C2_SDA BB_EN BB_INT_N PD_FLG_N
HUB_RST_N USBA1_IMON USBA2_IMON USBA1_FAULT_N USBA2_FAULT_N VBUS_HOST_DET VIN_SENSE""".split())
for _i in "12":
    for _k in ("SSTX","SSRX","D"):
        for _s in "PN": GLOBALS.add(f"PD{_i}_{_k}_{_s}")
EXTRA_GLOBALS=set()          # block files may add agreed extra interface nets here
FP={"R":{"0201":"Resistor_SMD:R_0201_0603Metric","0402":"Resistor_SMD:R_0402_1005Metric","0603":"Resistor_SMD:R_0603_1608Metric","0805":"Resistor_SMD:R_0805_2012Metric","1206":"Resistor_SMD:R_1206_3216Metric","2010":"Resistor_SMD:R_2010_5025Metric","2512":"Resistor_SMD:R_2512_6332Metric"},
    "C":{"0201":"Capacitor_SMD:C_0201_0603Metric","0402":"Capacitor_SMD:C_0402_1005Metric","0603":"Capacitor_SMD:C_0603_1608Metric","0805":"Capacitor_SMD:C_0805_2012Metric","1206":"Capacitor_SMD:C_1206_3216Metric","1210":"Capacitor_SMD:C_1210_3225Metric"}}
class Sheet:
    def __init__(s,name,title,paper="A3"):
        s.name,s.title,s.paper=name,title,paper
        s.parts=[]; s.wires=[]; s.texts=[]; s.boxes=[]; s.flags=[]
    def part(s,ref,sym,fp,value,at,rot=0,mirror=False,nets=None,lcsc="",mpn="",mfr="",desc="",ds="",dnp=False,unit=1,pkg="",in_bom=True):
        if any(p["ref"]==ref and p["unit"]==unit for p in s.parts): raise ValueError("duplicate "+ref)
        s.parts.append(dict(ref=ref,sym=sym,fp=fp,value=value,at=at,rot=rot,mirror=mirror,nets={str(k):v for k,v in (nets or {}).items()},
            lcsc=lcsc,mpn=mpn,mfr=mfr,desc=desc,ds=ds,dnp=dnp,unit=unit,pkg=pkg,in_bom=in_bom))
    def r(s,ref,value,a,b,at,rot=0,pkg="0402",**k):
        s.part(ref,"Device:R",FP["R"][pkg],value,at,rot,nets={"1":a,"2":b},pkg=pkg,**k)
    def c(s,ref,value,a,b,at,rot=0,pkg="0402",**k):
        s.part(ref,"Device:C",FP["C"][pkg],value,at,rot,nets={"1":a,"2":b},pkg=pkg,**k)
    def text(s,x,y,t,size=1.5): s.texts.append((x,y,t,size))
    def box(s,x1,y1,x2,y2,t=""): s.boxes.append((x1,y1,x2,y2,t))
    def wire(s,*pts): s.wires.append(list(pts))
    def flag(s,net,at): s.flags.append((net,at))     # PWR_FLAG on a rail fed through a passive part
