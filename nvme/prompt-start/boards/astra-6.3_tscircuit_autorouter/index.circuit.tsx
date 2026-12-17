import {bridge, socket, usb, xal4020, xtal} from "./footprints"

const region=(x1:number,y1:number,x2:number,y2:number)=>[
 {x:x1,y:y1},{x:x2,y:y1},{x:x2,y:y2},{x:x1,y:y2}]
const G="GND", V="V3V3", K="V1V0", B="VBUS"
const jmsLabels=`VDDREG VCCK1 SO SCK SI VCCO1 CE GPIO4 GPIO5 GPIO6 VCCO2 GPIO7 UART_TX UART_RX RSTn VBUS
DM DP AVDD33 AVDDL1 UTX1P UTX1N UTX2N UTX2P AVDDL2 URX1P URX1N URX2N URX2P AVDDL3 VCCK2 VCCO3
AVDDL4 PRX1N PRX1P AVDDL5 PTX1N PTX1P REXT AVDDL6 PRX0N PRX0P AVDDL7 PTX0N PTX0P AVDDL8 CLKN CLKP
AVDDL9 XIN XOUT XAVDDH VCCK3 PERSTn CLKREQn VCCO4 GPIO12 GPIO11 GPIO10 TME CC2 CC1 GND LXO EP`.split(/\s+/)
const jms=[B,K,"MISO","SCK","MOSI",V,"CSn","","","SENSE",V,"","","","RSTn",B,
 "DM","DP","LDO33",K,"UT1P","UT1N","UT2N","UT2P",K,"UR1P","UR1N","UR2N","UR2P",K,K,V,
 K,"PR1N","PR1P",K,"PT1N","PT1P","REXT",K,"PR0N","PR0P",K,"PT0N","PT0P",K,"CLKN","CLKP",
 K,"XI","XO",V,K,"PERSTn","CLKREQn",V,"","","",G,"CC2","CC1",G,"LX",G]
const typeC=[G,"TX1P","TX1N",B,"CC1","DP","DM","",B,"UR2N","UR2P",G,
 G,"TX2P","TX2N",B,"CC2","DP","DM","",B,"UR1N","UR1P",G,G,G,G,G]
const keyM:Record<number,string>={29:"PR1N",31:"PR1P",35:"PET1N",37:"PET1P",41:"PR0N",43:"PR0P",47:"PET0N",49:"PET0P",50:"PERSTn",52:"CLKREQn",53:"CLKN",55:"CLKP"}
for(const n of [1,3,9,15,21,27,33,39,45,51,57,71,73,75,76,77])keyM[n]=G
for(const n of [2,4,12,14,16,18,70,72,74])keyM[n]=V
const mPins=Array.from({length:77},(_,i)=>i+1).filter(n=>n<59||n>66)
const net=(name:string)=>"net."+name
function pins(labels:string[],values:string[],numbers=labels.map((_,i)=>i+1)){
 const pinLabels:Record<string,string>={},connections:Record<string,string>={},noConnect:string[]=[]
 numbers.forEach((n,i)=>{
   const id="pin"+n
   pinLabels[id]=labels[i]
   if(values[i])connections[id]=net(values[i])
   else noConnect.push(id)
 })
 const side=Math.ceil(labels.length/2)
 const pinAttributes:Record<string,any>={}
 numbers.forEach((n,i)=>{
   if(values[i]===G)pinAttributes["pin"+n]={requiresGround:true}
   if([V,K,B].includes(values[i])&&!["WP","HOLD","EN"].includes(labels[i]))pinAttributes["pin"+n]={requiresPower:true}
 })
 return {pinLabels,pinAttributes,connections,noConnect,schPinArrangement:{leftSide:labels.slice(0,side),rightSide:labels.slice(side).reverse()}}
}
const sections={link:"01   /   Type-C   •   JMS583   •   Socket 3",ac:"02   /   Transmit coupling",bias:"03   /   Configuration and reset",memory:"04   /   Boot and clock",buck:"05   /   3.3 V shared supply",core:"06   /   Core converter and bypass"}
function part(name:string,value:string,a:string,b:string,x:number,y:number,rot:number,section:keyof typeof sections,sx:number,sy:number,footprint:any="0402",bottom=false){
 const grouped:Record<string,[number,number,keyof typeof sections]>={
   R4:[-17,9,"link"],R5:[-17,6,"link"],R6:[-14.5,8,"link"],C9:[-14.5,5,"link"],C19:[-14.5,2,"link"],L2:[-6,9,"link"],
   C14:[1,-10,"buck"], C18:[2.5,-10,"buck"], R9:[-5.5,-10,"buck"],R10:[-2.8,-10,"buck"]
 }
 ;["C10","C15","C16","C24","C25","C26","C27"].forEach((n,i)=>grouped[n]=[6+1.65*i,-10,"core"])
 ;["C17","C20","C21","C22","C23"].forEach((n,i)=>grouped[n]=[6+1.65*i,-6,"core"])
 if(grouped[name]) [sx,sy,section]=grouped[name]
 const p={name,pcbX:x,pcbY:y,pcbRotation:rot,layer:bottom?"bottom" as const:"top" as const,schSheetName:"Adapter",schSectionName:section,schX:sx,schY:sy,schRotation:section==="ac"?0:270,
 footprint,connections:{pin1:net(a),pin2:net(b)}}
 if(name[0]==="L")return <inductor key={name} {...p} inductance={value}/>
 if(name[0]==="R")return <resistor key={name} {...p} resistance={value}/>
 return <capacitor key={name} {...p} capacitance={value}/>
}
const highSpeed=[...new Set([...typeC,...jms,...Object.values(keyM)].filter(n=>/^(UT|TX|UR|PR|PT|PET|CLK).*[PN]$/.test(n)))]
export default ()=>(
<board width={110} height={28} layers={4} thickness={1.6} title="NVMe 2280 | A0"
  autorouter="auto_local" minTraceWidth={.105} defaultTraceWidth={.13}
  minViaHoleEdgeToViaHoleEdgeClearance={.2} minViaHoleDiameter={.2} minViaPadDiameter={.42} minViaEdgeToPadEdgeClearance={.11}
  minTraceToPadEdgeClearance={.11} minPadEdgeToPadEdgeClearance={.1} minBoardEdgeClearance={.3}>
  <schematicsheet name="Adapter" sheetSize="ANSI_B" sheetIndex={0}/>
  {Object.entries(sections).map(([name,displayName])=><schematicsection key={name} name={name} displayName={displayName}/>)}
  <net name={G} isGroundNet nominalTraceWidth={.2}/>
  <net name={V} isPowerNet nominalTraceWidth={.35}/>
  <net name={K} isPowerNet nominalTraceWidth={.2}/>
  <net name={B} isPowerNet nominalTraceWidth={.36}/>
  <net name="SW" nominalTraceWidth={.55}/>
  <net name="LX" nominalTraceWidth={.24}/>
  {highSpeed.map(n=><net key={n} name={n} nominalTraceWidth={.2} routingPhaseIndex={0}/>)}
  <chip name="U1" manufacturerPartNumber="JMS583" footprint={bridge} pcbX={-39.85} pcbY={.3} schX={-10} schY={5}  schSheetName="Adapter" schSectionName="link"
    {...pins(jmsLabels,jms)} />
  <chip name="J1" manufacturerPartNumber="12401610E4#2A" footprint={usb} pcbX={-50.8} pcbY={-7.95} schX={-21} schY={5}  schSheetName="Adapter" schSectionName="link"
    {...pins(typeC.map((_,i)=>i<12?'A'+(i+1):i<24?'B'+(i-11):'SH'+(i-23)),typeC)}/>
  <chip name="J2" manufacturerPartNumber="1-2199230-6" footprint={socket} pcbX={-28.5} pcbY={0} schX={-2} schY={5}  schSheetName="Adapter" schSectionName="link"
    {...pins(mPins.map(n=>n>75?'TAB'+(n-75):'M'+n),mPins.map(n=>keyM[n]),mPins)}/>
  <hole diameter={2.2} pcbX={51.5} pcbY={0}/>
  {["1P","1N","2N","2P"].map((s,i)=>part("C"+(i+1),"100nF","UT"+s,"TX"+s,-42.6+i*1.05,-5.35,270,"ac",6,10-i*2))}
  {["1N","1P","0N","0P"].map((s,i)=>part("C"+(i+5),"220nF","PT"+s,"PET"+s,-34,[ -1.22,-.18,1.8,2.85][i],0,"ac",14,10-i*2))}
  {part("R1","5.1k","CC1",G,-51,-.9,180,"bias",2,-1)}
  {part("R2","5.1k","CC2",G,-48,-.9,180,"bias",4.5,-1)}
  {part("R3","12k","REXT",G,-35.5,-.25,180,"bias",7,-1,"0402",true)}
  {part("R4","10k",B,"SENSE",-45.2,1.2,180,"bias",9.5,-1)}
  {part("R5","15k","SENSE",G,-45.2,2.45,180,"bias",12,-1)}
  {part("R6","100k",V,"RSTn",-45.1,-2.8,90,"bias",14.5,-1,"0402",true)}
  {part("C9","3.3uF","RSTn",G,-45.6,-5.4,90,"bias",17,-1,"0603",true)}
  {part("R7","10k",V,"CLKREQn",-34,5.9,180,"bias",19.5,-1)}
  <chip name="U3" manufacturerPartNumber="W25Q16JVSNIQ" footprint="soic8_w6.9_p1.27_pl1.75_pw0.6" pcbX={-49.9} pcbY={5.4} pcbRotation={180}
    schX={-16} schY={-6}  schSheetName="Adapter" schSectionName="memory" {...pins(["CS","DO","DI","SCK","GND","WP","HOLD","VCC"],["CSn","MISO","MOSI","SCK",G,V,V,V],[1,2,5,6,4,3,7,8])}/>
  {part("C10","100nF",V,G,-53,1.4,180,"memory",-13.5,-6)}
  {part("R8","10k",V,"CSn",-45.25,4,180,"memory",-11,-6)}
  <chip name="Y1" manufacturerPartNumber="25 MHz" footprint={xtal} pcbX={-36.65} pcbY={8.4} schX={-18} schY={-10}  schSheetName="Adapter" schSectionName="memory"
    {...pins(["IN","CASE1","OUT","CASE2"],["XI",G,"XO",G])}/>
  {part("C11","15pF","XI",G,-37.1,5.75,180,"memory",-13.5,-10)}
  {part("C12","15pF","XO",G,-36,11.1,180,"memory",-11,-10)}
  <chip name="U2" manufacturerPartNumber="TPS563201DDCR" footprint="sot23_6_pl1.1" pcbX={-44.2} pcbY={8.7} layer="bottom" pcbRotation={0}
    schX={-6} schY={-6}  schSheetName="Adapter" schSectionName="buck" {...pins(["GND","SW","VIN","VFB","EN","VBST"],[G,"SW",B,"FB",B,"BST"])}/>
  {part("L1","2.2uH","SW",V,-39.3,8.7,180,"buck",-2,-6,xal4020,true)}
  {part("C13","100nF","BST","SW",-44.2,11.25,180,"buck",.4,-6,"0402",true)}
  {part("C14","10uF",B,G,-41.9,5.4,180,"buck",2.8,-6,"0805",true)}
  {part("C15","22uF",V,G,-35.8,8.65,270,"buck",-6,-10,"0805",true)}
  {part("C16","22uF",V,G,-33.6,8.65,270,"buck",-3.5,-10,"0805",true)}
  {part("R9","33.2k",V,"FB",-45.1,6.1,180,"buck",-1,-10,"0402",true)}
  {part("R10","10k","FB",G,-47.4,6.1,0,"buck",1.5,-10,"0402",true)}
  {part("L2","4.7uH","LX",K,-42.15,8.75,0,"core",6,-6,xal4020)}
  {part("C17","10uF",K,G,-39.75,11.95,0,"core",8.5,-6,"0805")}
  {part("C18","1uF",B,G,-45.1,5.55,180,"core",11,-6)}
  {part("C19","4.7uF","LDO33",G,-45,-1.15,270,"core",13.5,-6,"0603")}
  {part("C20","1uF",K,G,-44.9,2.8,180,"core",16,-6,"0402",true)}
  {part("C21","100nF",K,G,-34,-4.5,0,"core",18.5,-6)}
  {part("C22","100nF",K,G,-34,4.55,0,"core",6,-10)}
  {part("C23","100nF",K,G,-39.5,5.75,0,"core",8.5,-10)}
  {part("C24","100nF",V,G,-44.95,1.2,180,"core",11,-10,"0402",true)}
  {part("C25","100nF",V,G,-36.6,-5.4,0,"core",13.5,-10)}
  {part("C26","100nF",V,G,-39.25,4.65,0,"core",16,-10,"0402",true)}
  {part("C27","10uF",V,G,-21.7,-7,270,"core",18.5,-10,"0805",true)}
  <copperpour coveredWithSolderMask layer="inner1" connectsTo="net.GND" clearance={.16} boardEdgeMargin={.4}/>
  <copperpour coveredWithSolderMask layer="inner2" connectsTo="net.V3V3" clearance={.18} outline={region(-40.7,-13.55,54.55,13.55)}/>
  <copperpour coveredWithSolderMask layer="inner2" connectsTo="net.VBUS" clearance={.18} outline={region(-54.55,-13.55,-41,13.55)}/>
  <copperpour coveredWithSolderMask layer="bottom" connectsTo="net.V3V3" clearance={.18} outline={region(-38.9,5.8,-27,12.5)}/>
  <copperpour coveredWithSolderMask layer="bottom" connectsTo="net.VBUS" clearance={.18} outline={region(-54.55,-12.5,-40.8,10.2)}/>
  <silkscreentext text="N V M e    /    2 2 8 0" pcbX={12} pcbY={1.8} fontSize={2}/>
  <silkscreentext text="USB 10G    +    PCIe x2    /    A0" pcbX={12} pcbY={-2} fontSize={1}/>
  <silkscreentext text="5V   3A" pcbX={-50} pcbY={12.1} fontSize={.8}/>
  <silkscreencircle pcbX={51.5} pcbY={0} radius={2.7} strokeWidth={.16}/>
</board>)
