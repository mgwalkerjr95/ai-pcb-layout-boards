p='index.circuit.tsx'
s=open(p).read().replace('key:i,pcbX','pcbX').replace('<smtpad {...o}', '<smtpad key={i} {...o}').replace('<platedhole {...o}','<platedhole key={i} {...o}').replace('name:m.ref,pcbX','name:m.ref,pcbX')
s=s.replace('<schematicsheet name','<schematicsheet key={i} name').replace('<schematicsection name','<schematicsection key={i} name').replace('<net name','<net key={n} name').replace('db.parts.map(device)','db.parts.map(m=><React.Fragment key={m.ref}>{device(m)}</React.Fragment>)').replace('<hole pcbX={x}','<hole key={x+"_"+y} pcbX={x}')
s=s.replace("p.label.replace(/[^a-zA-Z0-9_]/g,\"_\")+'_'+p.num+'_'+(i+1)","(p.label===p.num?'P':'')+p.label.replace(/[^a-zA-Z0-9_]/g,'_')+'_'+(i+1)")
open(p,'w').write(s)
