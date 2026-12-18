/* Run the stock tscircuit KiCad Routing Tools WASM solver with previous copper fixed. */
import {KiCadRoutingToolsAutorouter} from '@tscircuit/krt-wasm'
const folder=process.argv[2]
const {srj,tracks,vias}=await Bun.file(folder+'/repair.json').json()
const layers=['top','inner1','inner2','bottom']
const block=(n,l,x,y,width,height)=>srj.obstacles.push({type:'rect',layers:l,center:{x,y},width,height,connectedTo:[n]})
function existing([n,l,w,p]){
 for(let i=1;i<p.length;i++){
  let [x,y]=p[i-1],dx=p[i][0]-x,dy=p[i][1]-y
  const steps=Math.max(1,Math.ceil(Math.min(Math.abs(dx),Math.abs(dy))/.08))
  for(let j=0;j<steps;j++){
   block(n,[l],x+dx*(j+.5)/steps,y+dy*(j+.5)/steps,w+Math.abs(dx)/steps,w+Math.abs(dy)/steps)
  }
 }
}
tracks.forEach(existing)
for(const [n,x,y] of vias)block(n,layers,x,y,.399,.399)
let ok=0
for(const connection of srj.connections){
 const runner=new KiCadRoutingToolsAutorouter({...srj,connections:[connection]}, {gridStep:.05,clearance:.1001,maxIterations:250000,viaCost:22000,turnCost:1000,hWeight:1.4})
 try{
 const results=await runner.solve()
 for(const t of results){
  let segment=[]
  const name=connection.name
  function finish(){
   if(segment.length>1){
    const tr=[name,segment[0].layer,segment[0].width,segment.map(q=>[q.x,q.y])]
    tracks.push(tr);existing(tr)
   }
   segment=[]
  }
  for(const pt of t.route){
   if(pt.route_type==='via'){
    finish()
    vias.push([name,pt.x,pt.y]);block(name,layers,pt.x,pt.y,.399,.399)
   } else segment.push(pt)
  }
  finish()
 }
 ok++
 console.log(connection.name,ok)
 }catch(e){console.log(connection.name,'unresolved',String(e).slice(0,65))}
 await Bun.write(folder+'/after.json',JSON.stringify({tracks,vias}))
}
