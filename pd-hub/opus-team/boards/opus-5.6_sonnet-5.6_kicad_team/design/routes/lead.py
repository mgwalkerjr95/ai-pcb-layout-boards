"""Copper the lead fixes before the autorouter runs: MCU ground pin straight to two vias under the chip."""
def route(c):
    c.track("GND",[(82.24,11.65),(83.95,11.65),(84.6,11.65)],0.2,"F")
    for x in (83.95,84.6): c.via("GND",x,11.65,0.45,0.2)
    import importlib.util as u,os; sp=u.spec_from_file_location('finish',os.path.join(os.path.dirname(os.path.abspath(__file__)),'finish.py')); finish=u.module_from_spec(sp); sp.loader.exec_module(finish) # ground vias right at these pads before the autorouter takes the space
    finish.stitch(c,0,("C201","C202","C203","C204","C205","C206","C806","C812","C803","C161","C318"))
