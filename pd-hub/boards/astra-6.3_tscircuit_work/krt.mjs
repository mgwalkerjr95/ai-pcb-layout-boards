import {KiCadRoutingToolsAutorouter} from '@tscircuit/krt-wasm'
const a=await Bun.file('work/krt.json').json()
const runner=new KiCadRoutingToolsAutorouter(a,{gridStep:0.1,clearance:0.113,maxIterations:200000,viaCost:16000,turnCost:1500,hWeight:1.45})
console.time('route')
const traces=await runner.solve()
console.timeEnd('route')
console.log(traces.length,JSON.stringify(traces[0]).slice(0,500))
await Bun.write('work/krt-results.json',JSON.stringify(traces))
