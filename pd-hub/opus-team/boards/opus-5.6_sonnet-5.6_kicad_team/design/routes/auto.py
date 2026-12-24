"""Applies the router results design/routes/auto*.json in order (written by design/tools/route_io.py)."""
import json,os,glob
def route(c):
    for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__))+"/auto*.json")):
        for r in json.load(open(f)):
            if "via" in r: c.via(r["net"],*r["via"],0.45,0.2)
            else: c.track(r["net"],r["pts"],r["w"],r["layer"])
