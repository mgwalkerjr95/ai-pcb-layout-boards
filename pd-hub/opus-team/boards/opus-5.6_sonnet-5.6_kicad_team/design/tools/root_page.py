"""Top sheet: a block diagram whose boxes are the real sheets; arrows are graphics, nets join by global labels."""
from sexp import Q
g=2.54
P=lambda x,y,w,h:(round(x*g,2),round(y*g,2),round(w*g,2),round(h*g,2))
POS={"power_in":P(10,14,28,14),"power_logic":P(10,40,28,14),
 "buckboost1":P(50,14,24,12),"buckboost2":P(50,32,24,12),
 "pdport1":P(88,14,28,14),"pdport2":P(88,34,28,14),
 "mcu":P(50,54,24,14),
 "host":P(10,82,24,14),"hub1":P(46,82,24,14),"hub2":P(82,82,24,14),"usba":P(118,72,26,12),"card":P(118,87,26,12)}
FILL={"pow":(255,238,225),"buc":(255,238,225),"pdp":(232,240,255),"mcu":(236,250,232),"hos":(232,240,255),"hub":(255,251,224),"usb":(232,240,255),"car":(232,240,255)}
def graphics(Render,uid,ru,sheets):
    o=[]; n=[0]
    def line(pts,col=(90,90,90),w=0.35):
        n[0]+=1
        o.append(["polyline",["pts"]+[["xy",round(x*g,2),round(y*g,2)] for x,y in pts],["stroke",["width",w],["type","solid"],["color",*col,1]],["fill",["type","none"]],["uuid",Q(uid("root","l",n[0]))]])
        (x1,y1),(x2,y2)=pts[-2:]; dx,dy=(x2>x1)-(x2<x1),(y2>y1)-(y2<y1); a=0.9; b=0.45
        n[0]+=1
        o.append(["polyline",["pts"]+[["xy",round(x*g,2),round(y*g,2)] for x,y in((x2-a*dx-b*dy,y2-a*dy-b*dx),(x2,y2),(x2-a*dx+b*dy,y2-a*dy+b*dx))],["stroke",["width",w],["type","solid"],["color",*col,1]],["fill",["type","none"]],["uuid",Q(uid("root","a",n[0]))]])
    def text(x,y,t,size=1.6,bold=False,col=None):
        n[0]+=1
        o.append(["text",Q(t),["exclude_from_sim","no"],["at",round(x*g,2),round(y*g,2),0],["effects",["font",["size",size,size]]+([["bold","yes"]] if bold else [])+([["color",*col,1]] if col else []),["justify","left","top"]],["uuid",Q(uid("root","t",n[0]))]])
    for s in sheets:
        if s.name in POS:
            x,y,w,h=(v/g for v in POS[s.name]); 
            import textwrap
            text(x+1,y+1.4,"\n".join(textwrap.wrap(s.title,int(w*1.75))),1.5)
    R=(190,40,30); B=(30,70,190); G=(30,130,50)
    text(10,5,"USB-C PD hub: 24 V 6 A in, 2x USB-C PD 45 W, 2x USB-A 5 V 1.5 A CDP, SD card, 5 Gb/s",3.2,True)
    text(10,8.6,"Each box is a sheet (double-click). Nets cross sheets by global labels; the arrows are a guide only. Red: power, blue: USB data, green: control.",1.6)
    line([(38,18),(50,18)],R,.6); text(39,16.2,"+24V",1.6,col=R); line([(44,18),(44,38),(50,38)],R,.6); 
    line([(24,28),(24,40)],R,.6); text(25,33,"+5V, +24V",1.6,col=R)
    line([(74,18),(88,18)],R,.6); text(75.5,16.2,"VPD1 5-20 V",1.6,col=R); line([(74,38),(88,38)],R,.6); text(75.5,36.2,"VPD2 5-20 V",1.6,col=R)
    line([(38,47),(44,47),(44,58),(50,58)],R,.6); text(39,45.2,"+3V3",1.6,col=R)
    line([(62,54),(62,44)],G); text(63,48,"I2C1, BB_EN, INT",1.6,col=G)
    line([(74,58),(82,58),(82,24),(88,24)],G); line([(82,44),(88,44)],G); text(83.5,56,"UCPD CC1/CC2, I2C1, VCONN enables,\nmux SEL/OE, current + VBUS sense",1.6,col=G)
    line([(74,64),(94,64),(94,82)],G); text(76,62.2,"I2C2 (SMBus), HUB_RST_N",1.6,col=G)
    line([(94,68),(131,68),(131,72)],G); text(107,66.2,"USB-A current sense",1.6,col=G)
    line([(34,89),(46,89)],B,.6); text(35.5,87.2,"5G + USB2",1.6,col=B); line([(70,89),(82,89)],B,.6); text(71.5,87.2,"5G + USB2",1.6,col=B)
    line([(106,86),(112,86),(112,78),(118,78)],B,.6); line([(106,92),(112,92),(112,93),(118,93)],B,.6)
    line([(58,82),(58,72),(122,72),(122,62),(110,62),(110,48)],B,.6) if False else line([(66,82),(66,76),(78,76),(78,52),(102,52),(102,48)],B,.6)
    line([(78,52),(78,30),(102,30),(102,28)],B,.6); text(67,73.8,"C1, C2: 5G + USB2",1.6,col=B)
    return o,[]
