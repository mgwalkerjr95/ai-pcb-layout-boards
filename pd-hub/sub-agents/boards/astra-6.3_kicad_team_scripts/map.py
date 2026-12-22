from engine import *
import fpmod,html
load(['usb','mcu','rails','pd','hubs'])
rows=[]
for p in sorted(parts.values(),key=lambda p:p.ref):
    a=readfp(p);fpmod.courtyard(a)
    pts=[xy(p,*v[1:3]) for b in a if type(b)==list and str(get(b,'layer',['',''])[1]).endswith('CrtYd') for v in b if type(v)==list and str(v[0]) in ('start','end')]
    xx,yy=zip(*pts)
    pins=[[b.num,b.x,b.y,b.w,b.h,b.drill,b.net,p.names.get(b.num,'')]for b in pads if b.p==p]
    rows.append([p.ref,p.value,p.mpn,p.lcsc,p.side,p.desc,min(xx),min(yy),max(xx),max(yy),pins,p.footprint])
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Orbit · Component locator</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f5f7f7;color:#112d37;font:14px ui-sans-serif,system-ui,sans-serif}header{display:flex;align-items:center;gap:20px;padding:18px 24px;border-bottom:1px solid #d5dfe4;background:white}strong{font-size:20px;letter-spacing:3px} header b{font-size:12px;color:#297b6a;letter-spacing:2px} main{display:grid;grid-template-columns:minmax(400px,1fr) minmax(350px,32vw);height:calc(100vh - 64px)}article{display:flex;flex-direction:column;justify-content:center;padding:20px;min-height:0}aside{border-left:1px solid #d5dfe4;display:flex;flex-direction:column;min-height:0;background:white}nav{display:flex;gap:6px;align-items:center;margin:0 0 12px}button,input,select{font:inherit;border:1px solid #c6d0d2;background:white;padding:9px 12px;border-radius:6px;color:inherit}button{cursor:pointer}button.active{background:#133d45;color:white}select{margin-left:auto;width:145px}svg{width:100%;min-height:0;flex:1}svg text{pointer-events:none}g.part{cursor:pointer}g.part:hover rect:first-child{stroke:white;stroke-width:.15}#list{overflow:auto;flex:1}.row{display:flex;gap:6px;padding:11px 16px;border-top:1px solid #e4ebed;cursor:pointer;font-size:13px}.row:hover{background:#f0f8f5}.row b{min-width:48px}.row em{margin-left:auto;color:#597477;text-align:right;font-style:normal;font-size:11px}.sel{background:#fff0cf}#finder{padding:15px}input{width:100%}#info{padding:18px;background:#ecf3f4;overflow:auto;max-height:37vh}h2{margin:0 0 10px;font-size:17px}p{line-height:1.5;margin:7px 0 0}a{color:#137361}small{color:#496770}table{border-collapse:collapse;width:100%;font-size:12px;margin-top:10px}td{padding:4px;border-bottom:1px solid #cdd}td:last-child{color:#137361;cursor:pointer}.tag{color:#a24f09}footer{padding-top:10px;display:flex;justify-content:space-between;gap:18px;font-size:12px} @media(max-width:870px){main{display:block;height:auto}article{height:70vh}aside{height:90vh}header{gap:8px;padding:14px}header b{font-size:10px}nav{flex-wrap:wrap}select{margin-left:0}}</style>
<header><strong>ORBIT</strong><b>USB-C PD HUB</b><span style="margin-left:auto">Component locator &nbsp; / &nbsp; A0</span></header>
<main><article><nav><button id="front">Front</button><button id="back">Back</button><button id="reset">Fit</button><select id="signal"><option value="">Trace a net</option></select></nav>
<svg id="pcb" viewBox="-1 -1 102 82"></svg>
<footer><span id="hint">Select a part or search by reference. Scroll to zoom.</span><span>100 × 80 mm</span></footer></article><aside><div id="finder"><input id="query" type="search" placeholder="Find a part, pin or net"></div><section id="info"></section><div id="list"></div></aside></main>
<script>
const parts=PARTSJSON, [vias,traces]=GEOMJSON;
const $=a=>document.getElementById(a), esc=s=>String(s||'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
let side='F',chosen='',net='',vb=[-1,-1,102,82];
const X=x=>side==='F'?x:100-x;
const pal=['#194954','#604628','#244868','#244868','#515062','#515062','#265c54','#265c54','#603c59'];
function show(){
 $('front').className=side==='F'?'active':'';
 $('back').className=side==='B'?'active':'';
 let g='<rect width="100" height="80" rx=".25" fill="#10343c"/>';
 for(const x of [4,96])for(const y of [4,76])g+='<circle cx="'+x+'" cy="'+y+'" r="3.15" fill="none" stroke="#5a8388" stroke-width=".18"/><circle cx="'+x+'" cy="'+y+'" r="1.6" fill="#f5f7f7"/>';
 for(const [n,x,y,u,v,z,w] of traces)if(n===net||(!net&&z===(side==='F'?0:1)))g+='<path d="M'+X(x)+','+y+' L'+X(u)+','+v+'" stroke="'+(net?(z===(side==='F'?0:1)?'#ffc053':'#ff907a'):'#255059')+'" stroke-width="'+Math.max(w,net?.23:.1)+'" stroke-linecap="round"/>';
 for(const [r,val,mpn,id,face,desc,x,y,u,v,pins]of parts){
 if(face!==side)continue;
 let c=+r.match(/[0-9]/)[0],w=u-x,h=v-y,a=Math.min(X(x),X(u)),on=r===chosen,match=net&&pins.some(t=>t[6]===net),sz=Math.min(1.28,Math.max(w,h)*.30,Math.min(w,h)*.64);
 g+='<g class="part" data-id="'+r+'" opacity="'+(net&&!match&&!on?.38:1)+'"><title>'+esc(r+'  '+val+'  '+mpn)+'</title>';
 g+='<rect x="'+a+'" y="'+y+'" width="'+w+'" height="'+h+'" rx=".13" stroke="'+(on?'#fff':'#8ba7a4')+'" stroke-width="'+(on?.18:.042)+'" fill="'+(on?'#dc8621':match?'#9c511f':pal[c])+'"/>';
 for(const [num,px,py,pw,ph,dr,n]of pins){
 let hi=net&&n===net;
 if(Math.min(w,h)>1.5||hi)g+='<rect x="'+(X(px)-pw/2)+'" y="'+(py-ph/2)+'" width="'+pw+'" height="'+ph+'" rx=".06" fill="'+(hi?'#ffb227':num==='1'?'#ecc383':'#92adb1')+'" opacity="'+(hi?1:.45)+'"/>';
 }
 g+='<text text-anchor="middle" transform="translate('+(a+w/2)+' '+(y+h/2)+') rotate('+(w<h?-90:0)+')" font-family="Arial,sans-serif" font-weight="bold" font-size="'+sz+'" y="'+(.35*sz)+'" fill="#fff">'+r+'</text></g>';
 }
 $('pcb').innerHTML=g;
 $('pcb').setAttribute('viewBox',vb.join(' '));
 $('hint').textContent=net?net+'   /   amber on selected side, coral on other layers. Zones omitted.':'Select a part. Scroll to zoom. Back view is mirrored.';
}
function list(){
 let q=$('query').value.toLowerCase().trim();
 $('list').innerHTML=parts.filter(p=>JSON.stringify(p).toLowerCase().includes(q)&&(!net||p[10].some(t=>t[6]===net))).map(([r,v,m,id,s])=>'<div class="row '+(chosen===r?'sel':'')+'" data-id="'+r+'"><b>'+r+'</b>'+esc(v)+'<em>'+s+' &nbsp; '+esc(m)+'</em></div>').join('');
}
function pick(r){
 let p=parts.find(t=>t[0]===r);if(!p)return;
 let [ref,v,m,id,s,d,x,y,u,b,pins,fp]=p;chosen=r;side=s;
 $('info').innerHTML='<h2>'+ref+' &nbsp; '+esc(v)+'</h2><small>'+esc(m)+' &nbsp; <a href="https://jlcpcb.com/partdetail/'+id+'">'+id+'</a></small><p>'+esc(d)+'</p><p><small>'+esc(fp)+'</small></p>'+(['J300','U601','U701'].includes(r)?'<p class="tag">Source separately</p>':'')+'<table>'+pins.filter(t=>t[0]).map(t=>'<tr><td>'+t[0]+'</td><td>'+esc(t[7])+'</td><td data-net="'+esc(t[6])+'">'+esc(t[6]||'NC')+'</td></tr>').join('')+'</table>';
 let cx=X((x+u)/2),cy=(y+b)/2;
 if(vb[2]<100)vb=[cx-vb[2]/2,cy-vb[3]/2,vb[2],vb[3]];
 list();show();
}
function fit(){vb=[-1,-1,102,82];show()}
function signal(n){$('signal').value=net=n;list();show()}
for(const n of [...new Set(traces.map(t=>t[0]))].sort())$('signal').add(new Option(n,n));
$('pcb').onwheel=e=>{e.preventDefault();let pt=new DOMPoint(e.clientX,e.clientY).matrixTransform($('pcb').getScreenCTM().inverse()),k=e.deltaY>0?1.2:1/1.2;if(vb[2]*k>102)return fit();if(vb[2]*k<7)return;vb=[pt.x+(vb[0]-pt.x)*k,pt.y+(vb[1]-pt.y)*k,vb[2]*k,vb[3]*k];$('pcb').setAttribute('viewBox',vb.join(' '))};
document.onclick=e=>{let a=e.target.closest('[data-id]');if(a)pick(a.dataset.id);if(e.target.dataset.net)signal(e.target.dataset.net)};
$('front').onclick=()=>{side='F';fit()};$('back').onclick=()=>{side='B';fit()};$('reset').onclick=()=>{signal('');fit()};$('query').oninput=list;$('signal').onchange=e=>signal(e.target.value);
pick('U200');
</script></html>'''
Path('Locator.html').write_text(page.replace('PARTSJSON',json.dumps(rows)).replace('GEOMJSON',Path('paths.json').read_text()))
