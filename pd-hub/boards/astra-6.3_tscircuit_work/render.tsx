import {Circuit} from "@tscircuit/core"
import React from "react"
import Hub from '../index.circuit'
const c=new Circuit()
c.schematicDisabled=true
c.routingDisabled=true
c.add(<Hub/>)
await c.renderUntilSettled()
await Bun.write("work/quick.json",JSON.stringify(c.getCircuitJson()))
