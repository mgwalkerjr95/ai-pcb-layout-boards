import React from "react"
import db from "./design/hub.json"
import loc from "./design/positions.json"
import sourcing from "./design/sourcing.json"
type Device = typeof db.parts[number]
function footprint(m:Device){
 return <footprint insertionDirection={m.ref==='J7'?'from_left':m.ref==='J8'?'from_above':['J1','J2'].includes(m.ref)?'from_top':m.ref.startsWith('J')?'from_bottom':undefined}>
  {m.pins.map((p,i)=>{
    const o={pcbX:p.x,pcbY:p.y,portHints:["pin"+(i+1)]}
    if(!p.drill)return <smtpad key={i} {...o} layer="top" shape="rect" width={p.w} height={p.h}/>
    if(!p.slot)return <platedhole key={i} {...o} shape="circle" holeDiameter={p.drill} outerDiameter={p.w}/>
    return <platedhole key={i} {...o} shape="pill" outerWidth={p.w} outerHeight={p.h} holeWidth={p.w>p.h?p.slot:p.drill} holeHeight={p.w>p.h?p.drill:p.slot}/>
  })}
  {m.holes.map(([x,y,d],i)=><hole key={'hole'+i} pcbX={x} pcbY={y} diameter={d}/>)}
 </footprint>
}
function device(m:Device){
 const id='S'+m.section
 const [schX,schY]=(loc as Record<string,number[]>)[m.ref]
 const code=(sourcing as Record<string,string>)[m.ref] ?? m.code
 const props={name:m.ref,pcbX:m.x,pcbY:m.y,schSheetName:id,schSectionName:"Block"+id,schX,schY,
 supplierPartNumbers:code?{jlcpcb:[code]}:undefined,
 footprint:footprint(m),
 connections:Object.fromEntries(m.pins.flatMap((p,i)=>p.net==="-"?[]:[["pin"+(i+1),"net."+p.net]]))}
 const val=m.value.split(" ")[0].replace("4u7","4.7u").replace("4n7","4.7n")
 const rot=(["GND"].includes(m.pins[0].net) || ["R23","R36","R55"].includes(m.ref))?90:270
 if(m.ref==="F1")return <fuse {...props} currentRating="7A" voltageRating="125V" schRotation={rot}/>
 if(m.ref.startsWith("R"))return <resistor {...props} resistance={val} schRotation={rot}/>
 if(m.ref.startsWith("C"))return <capacitor {...props} capacitance={val+"F"} schRotation={rot}/>
 if(m.ref.startsWith("L"))return <inductor {...props} inductance={val} schRotation={rot}/>
 if(m.value.endsWith('LED'))return <led {...props} color={val} schRotation={rot}/>
 if(m.ref.startsWith("D"))return <diode {...props} manufacturerPartNumber={m.value} schRotation={rot}/>
 const labels=Object.fromEntries(m.pins.map((p,i)=>["pin"+(i+1),(p.label===p.num?'P':'')+p.label.replace(/[^a-zA-Z0-9_]/g,'_')+'_'+(i+1)]))
 return <chip {...props} manufacturerPartNumber={m.value} pinLabels={labels}
 noConnect={m.pins.flatMap((p,i)=>p.net==='-'?['pin'+(i+1)]:[])}/>
}
const nets=[...new Set(db.parts.flatMap(m=>m.pins.map(p=>p.net)))].filter(k=>k!=='-')
export default ()=><board schTraceAutoLabelEnabled width={100} height={80} thickness={1.6} layers={4}
 pcbStyle={{viaHoleDiameter:0.2,viaPadDiameter:0.4}} minTraceWidth={0.1} defaultTraceWidth={0.12} routeRemaining={false}>
 {db.pages.map((title,i)=><schematicsheet key={i} name={'S'+(i+1)} displayName={title} sheetIndex={i} sheetSize="ANSI_B"/>)}
 {db.pages.map((title,i)=><schematicsection key={i} name={'BlockS'+(i+1)} displayName={title}/>)}
 {nets.map(n=><net key={n} name={n} isGroundNet={n==='GND'} isPowerNet={['V33','V12','V5','VIN'].includes(n)}
 nominalTraceWidth={/^(JACK|VIN|FUSED)$/.test(n)?1.8:/^(V5|C[12](OUT|BUS|SRC))$/.test(n)?0.9:/(TX|RX|RAW|RET|T1|T2|R1|R2)[PN]$/.test(n)?.1905:0.12}/>)}
 {db.parts.map(m=><React.Fragment key={m.ref}>{device(m)}</React.Fragment>)}
 {[-46,46].flatMap(x=>[-36,36].map(y=><hole key={x+"_"+y} pcbX={x} pcbY={y} diameter={3.2}/>))}
</board>
