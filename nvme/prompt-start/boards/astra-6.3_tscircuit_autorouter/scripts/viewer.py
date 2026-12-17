"""Offline layer and net viewer. Reads the completed board without changing routes."""
import json,sys
data=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'dist/index/circuit.json'))
types=['pcb_via','pcb_smtpad','pcb_hole','pcb_plated_hole','pcb_trace','pcb_copper_pour','pcb_component','pcb_port','source_port','source_component','source_trace','source_net']
s='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NVMe 2280 · Copper review</title>
<style>body{font:15px system-ui;background:#eff3f6;color:#142f44;margin:3vw}h1{font-size:24px;margin:0 0 7px}header{margin-bottom:20px}small{color:#50677b;font-size:14px}button,select{background:white;border:1px solid #c4d0db;border-radius:7px;padding:9px 14px;color:inherit;font:inherit;margin:0 3px 8px 0;cursor:pointer}button.sel{background:#14475b;color:white}canvas{display:block;width:100%;height:58vh;background:#0a1925;border-radius:10px;touch-action:none}#status{margin:12px 0;font:14px monospace;color:#14625a}label{white-space:nowrap}p{font-size:14px}b{color:#0b7669}</style>
<header><h1>NVMe 2280 &nbsp; / &nbsp; Copper review</h1><small>A0 &nbsp; · &nbsp; 110 × 28 mm &nbsp; · &nbsp; JLC04161H-7628 &nbsp; · &nbsp; All layers viewed from above</small></header>
<nav id="tabs"></nav><button id="all">Full board</button><button id="detail">Electronics</button>
<select id="net"><option value="">All nets</option></select> <label><input id="names" type="checkbox" checked> References</label> &nbsp;<label><input id="planes" type="checkbox" checked> Pours</label>
<canvas id="pcb"></canvas><div id="status">Move over a pad to identify its pin and net.</div>
<p>Scroll to zoom. Drag to pan. Select a pad to highlight its net. <b>Review only</b> &nbsp; The display shows nominal copper and holes. See the Gerbers for mask, paste and legend.</p>
<script>
const data=BOARD_JSON;
const get=t=>data.filter(a=>a.type==t), $=id=>document.getElementById(id), cv=$('pcb'),c=cv.getContext('2d');
const idx=t=>Object.fromEntries(get(t).map(a=>[a[t+'_id'],a])), comps=idx('source_component'),ns=idx('source_net'),ports=idx('source_port'), traces=idx('pcb_trace');
const pn=Object.fromEntries(get('source_trace').map(a=>[a.connected_source_port_ids[0],ns[a.connected_source_net_ids[0]].name]));
const pads=idx('pcb_port'),net=$('net'),colors={top:'#fd987b',inner1:'#40ceab',inner2:'#f3bf55',bottom:'#61b8ff'};
let layer='top',cx=-37,cy=0,w=39,S=1,drag=null;
for(const n of Object.values(ns).map(a=>a.name).sort())net.add(new Option(n,n));
const btns=Object.keys(colors).map((l,i)=>{let b=document.createElement('button');b.innerText=['L1   Top','L2   Ground + signals','L3   Power + signals','L4   Bottom'][i];b.onclick=()=>{layer=l;draw()};$('tabs').appendChild(b);return b});
function draw(){
 btns.forEach((b,i)=>b.className=Object.keys(colors)[i]===layer?'sel':'');
 const W=cv.width=cv.clientWidth*devicePixelRatio,H=cv.height=cv.clientHeight*devicePixelRatio;
 S=Math.min(W/w,H/(w*0.77));if(w>100)S=Math.min(W/w,H/32);
 c.setTransform(S,0,0,-S,W/2-cx*S,H/2+cy*S);c.lineCap='round';
 c.strokeStyle='#8ba6ba';c.lineWidth=.07;c.fillStyle='#102939';c.fillRect(-55,-14,110,28);c.strokeRect(-55,-14,110,28);
 function paint(n,col=colors[layer]){c.globalAlpha=net.value&&n!==net.value?.14:1;c.strokeStyle=c.fillStyle=net.value&&n===net.value?'#fff567':col}
 function ln(a,b,width){c.lineWidth=width;c.beginPath();c.moveTo(a.x,a.y);c.lineTo(b.x,b.y);c.stroke()}
 function pill(a,w,h){let x=Math.max(w-h,0)/2,y=Math.max(h-w,0)/2;ln({x:a.x-x,y:a.y-y},{x:a.x+x,y:a.y+y},Math.min(w,h))}
 if($('planes').checked)for(let a of get('pcb_copper_pour'))if(a.layer===layer){
 let p=a.brep_shape;paint(ns[a.source_net_id].name);c.globalAlpha*=.45;c.beginPath();
 for(let r of [p.outer_ring,...p.inner_rings]){r.vertices.forEach((v,i)=>i?c.lineTo(v.x,v.y):c.moveTo(v.x,v.y));c.closePath()}c.fill('evenodd')}
 for(let a of get('pcb_trace')){paint(ns[a.connection_name].name);a.route.forEach((p,i)=>{let q=a.route[i+1];if(p.layer===layer&&q?.layer===layer)ln(p,q,p.width)})}
 for(let a of get('pcb_smtpad'))if(a.layer===layer){paint(pn[pads[a.pcb_port_id].source_port_id],'#ffdf91');c.fillRect(a.x-a.width/2,a.y-a.height/2,a.width,a.height)}
 for(let a of get('pcb_plated_hole')){paint('GND','#ffdf91');pill(a,a.outer_width,a.outer_height)}
 for(let a of get('pcb_via')){paint(ns[traces[a.pcb_trace_id].connection_name].name,'#afd4d5');pill(a,a.outer_diameter,a.outer_diameter)}
 c.globalAlpha=1;c.strokeStyle='#06121c';for(let t of ['pcb_via','pcb_plated_hole','pcb_hole'])for(let a of get(t))pill(a,a.hole_diameter||a.hole_width,a.hole_diameter||a.hole_height);
 if($('names').checked)for(let a of get('pcb_component'))if(a.layer===layer){let v=comps[a.source_component_id];c.save();c.translate(a.center.x,a.center.y);c.scale(1,-1);c.font=(a.width>3&&a.height>2?'.77':'.38')+'px sans-serif';c.lineWidth=.13;c.textAlign='center';c.fillStyle='white';c.textBaseline='middle';c.strokeText(v.name,0,0);c.fillText(v.name,0,0);c.restore()}
}
function pos(e){return [cx+(e.offsetX-cv.clientWidth/2)*devicePixelRatio/S,cy-(e.offsetY-cv.clientHeight/2)*devicePixelRatio/S]}
function hit(e){let [x,y]=pos(e),a=Object.values(pads).find(a=>a.layers.includes(layer)&&Math.hypot(x-a.x,y-a.y)<.32),v=ports[a?.source_port_id];$('status').textContent=x.toFixed(2)+' , '+y.toFixed(2)+' mm     '+(v?comps[v.source_component_id].name+'   pin '+v.pin_number+'   '+v.name+'   /   '+(pn[v.source_port_id]||'NC'):'');return v?pn[v.source_port_id]:null}
cv.onpointerdown=e=>{drag=[e.clientX,e.clientY,cx,cy];cv.setPointerCapture(e.pointerId)};
cv.onpointermove=e=>{if(drag){cx=drag[2]-(e.clientX-drag[0])*devicePixelRatio/S;cy=drag[3]+(e.clientY-drag[1])*devicePixelRatio/S;draw()}hit(e)};
cv.onpointerup=e=>{if(drag&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<3){net.value=hit(e)||'';draw()}drag=null};
cv.onwheel=e=>{e.preventDefault();let [x,y]=pos(e);w=Math.max(3,Math.min(125,w*Math.exp(e.deltaY*.0015)));draw();let [x2,y2]=pos(e);cx+=x-x2;cy+=y-y2;draw()};
$('detail').onclick=()=>{cx=-37;cy=0;w=39;draw()};$('all').onclick=()=>{cx=cy=0;w=116;draw()};net.onchange=$('names').onchange=$('planes').onchange=window.onresize=draw;draw()
</script>'''
open('release/board.html','w').write(s.replace('BOARD_JSON',json.dumps([a for a in data if a['type'] in types],separators=(',',':'))))
