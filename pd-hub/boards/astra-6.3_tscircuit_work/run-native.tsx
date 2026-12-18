import {Circuit} from "@tscircuit/core"
import React from "react"
import Hub from '../index.circuit'
const c=new Circuit()
c.schematicDisabled=true
const board=Hub()
c.add(React.cloneElement(board,{routeRemaining:true,autorouter:"auto_local"}))
c.on("autorouting:progress",(e:any)=>{if(e.progress!==last)console.log(e.progress,e.solverName);last=e.progress})
let last=0
await c.renderUntilSettled()
await Bun.write("work/native.json",JSON.stringify(c.getCircuitJson()))
