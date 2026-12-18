import {KiCadRoutingToolsAutorouter} from '@tscircuit/krt-wasm'
const a=await Bun.file('work/krt.json').json()
a.connections=a.connections.filter(k=>['LED_PWR','V5','C2TXP'].includes(k.name))
const runner=new KiCadRoutingToolsAutorouter(a,{gridStep:0.075,clearance:0.105,maxIterations:200000,viaCost:16000,turnCost:1500,hWeight:1.45})
console.time('route')
const t=await runner.solve()
console.timeEnd('route')
console.log(t.length,JSON.stringify(t[0]).slice(0,800))
