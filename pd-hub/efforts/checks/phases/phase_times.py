"""Time per design phase for each effort run. Reads ev_<run>.json (events.py) and phase_<run>.json (sorted by RUBRIC.md).
Time rule: the run's clock is cut at the end of every sorted event (command, web search, picture viewed); each piece, which is
the model's thinking before the event plus the event's own run time, goes to that event's phase. An event with `also` gives
2/3 to `phase` and 1/3 to `also`. The piece after the last sorted event (the final message) goes to outputs.
Writes phase_times.json."""
import json, collections
RUNS = [("low", "h2"), ("medium", "h3"), ("high", "h1"), ("xhigh", "h4"), ("max", "h5")]
PH = ["research", "circuit", "placement", "routing", "checking", "outputs", "compaction"]   # compaction: Codex condensing the run's own history (its ContextCompaction item), no design work
res = {}
for key, run in RUNS:
    d = json.load(open(f"ev_{run}.json")); T = d["T"]; ev = d["ev"]
    ph = {p["i"]: p for p in json.load(open(f"phase_{run}.json"))}
    want = {i for i, e in enumerate(ev) if e["kind"] in ("cmd", "web", "ImageView")}; assert want == set(ph), (run, want ^ set(ph))
    for i, e in enumerate(ev):
        if e["kind"] == "ContextCompaction": ph[i] = dict(i=i, phase="compaction", why="context compaction")
    tot = collections.Counter(); runt = collections.Counter(); n = collections.Counter(); segs = []; cur = 0.0
    for i in sorted(ph, key=lambda i: (ev[i]["e"], i)):
        e, p = ev[i], ph[i]; assert p["phase"] in PH and p.get("also", PH[0]) in PH
        end = max(cur, min(e["e"], T)); dur = end - cur; run_s = max(0.0, min(e["e"], T) - max(e["s"], 0))
        sh = {p["phase"]: 1.0} if not p.get("also") else {p["phase"]: 2 / 3, p["also"]: 1 / 3}
        for k, w in sh.items(): tot[k] += dur * w; runt[k] += min(run_s, dur) * w
        n[p["phase"]] += 1
        if dur > 0: segs.append([round(cur, 1), round(end, 1), p["phase"], p.get("also"), i])
        cur = end
    tot["outputs"] += T - cur; segs.append([round(cur, 1), round(T, 1), "outputs", None, -1])
    assert abs(sum(tot.values()) - T) < 1e-6
    res[key] = dict(run=run, T=T, minutes={k: round(tot[k] / 60, 2) for k in PH}, running={k: round(runt[k] / 60, 2) for k in PH}, events=dict(n), segs=segs)
    print(f"{key:7s} T {T/60:5.1f} | " + " ".join(f"{k} {tot[k]/60:5.1f} ({100*tot[k]/T:2.0f}%)" for k in PH) + f" | commands running {sum(runt.values())/60:.1f} min")
    big = sorted(segs, key=lambda s: s[0] - s[1])[:7]
    for s in big:
        if s[4] >= 0 and 0: print(f"      {(s[1]-s[0]):4.0f} s  at {s[0]/60:4.1f} min  {s[2]}{'+'+s[3] if s[3] else ''}: #{s[4]} {ph[s[4]]['why']}  (ran {ev[s[4]]['e']-ev[s[4]]['s']:.0f} s)")
json.dump(res, open("phase_times.json", "w"), indent=0)
