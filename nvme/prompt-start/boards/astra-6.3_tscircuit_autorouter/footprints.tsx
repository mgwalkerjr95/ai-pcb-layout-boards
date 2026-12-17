// Coordinates in mm, looking at L1. Connector footprints face their mating edges.
const land = (pin:number, x:number,y:number,w:number,h:number) =>
  <smtpad key={pin} portHints={["pin"+pin]} layer="top" shape="rect" pcbX={x} pcbY={y} width={w} height={h}/>
const row = (n:number) => Array.from({length:n},(_,i)=>i)
export const bridge = <footprint><courtyardrect width={8.7} height={8.7}/>
  {row(16).map(i=>land(i+1,-3.89,3-i*.4,.72,.2))}
  {row(16).map(i=>land(i+17,-3+i*.4,-3.89,.2,.72))}
  {row(16).map(i=>land(i+33,3.89,-3+i*.4,.72,.2))}
  {row(16).map(i=>land(i+49,3-i*.4,3.89,.2,.72))}
  {land(65,0,0,4.46,4.46)}
  <silkscreencircle pcbX={-3.92} pcbY={3.92} radius={0.18} strokeWidth={0.14} />
</footprint>
// Amphenol 12401610E4#2A, KiCad Connector_USB, rotated with the mouth towards -X.
// 1..12 A, 13..24 B, then four independent shield slots.
export const usb = <footprint insertionDirection="from_left"><courtyardrect pcbX={.75} width={9.4} height={10}/>
  {row(12).map(i=>land(i+1,5.02,2.75-i*.5,.7,.3))}
  {row(12).map(i=>land(i+13,3.32,-2.5+i*.5,.7,.3))}
  {[[3.11,4.13],[3.11,-4.13],[-2.84,4.49],[-2.84,-4.49]].map(([x,y],i)=>
    <platedhole key={i} shape="pill" pcbX={x} pcbY={y} outerWidth={1.5} outerHeight={.9} holeWidth={1.1} holeHeight={.5} portHints={["pin"+(25+i)]}/>)}
  <hole pcbX={4.36} pcbY={3.6} diameter={.65}/>
  <hole pcbX={4.36} pcbY={-3.6} diameter={.95}/>
</footprint>
// M.2 r1.0 Fig 51, Key M. Origin at the card seating plane. 76/77 are anchors.
export const socket = <footprint insertionDirection="from_above"><courtyardrect pcbX={.25} width={9.4} height={22.4}/>
  {row(75).map(i=>i+1).filter(n=>n<59||n>66).map(n=>land(n,n%2?-3.525:4.025,(n-38)*.25,1.55,.3))}
  {land(76,-2.925,-10.35,2.75,1.2)}{land(77,-2.925,10.35,2.75,1.2)}
  <hole pcbX={1.75} pcbY={-10} diameter={1.1}/>
  <hole pcbX={1.75} pcbY={10} diameter={1.6}/>
</footprint>
export const xal4020 = <footprint><courtyardrect width={4.35} height={4.35}/>{land(1,-1.185,0,.98,3.4)}{land(2,1.185,0,.98,3.4)}</footprint>
export const xtal = <footprint><courtyardrect width={3.8} height={3.1}/>{land(1,-1.1,-.85,1.4,1.2)}{land(2,1.1,-.85,1.4,1.2)}
  {land(3,1.1,.85,1.4,1.2)}{land(4,-1.1,.85,1.4,1.2)}</footprint>
