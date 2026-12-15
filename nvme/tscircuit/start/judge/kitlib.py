"""Helpers for judge/referee.py and judge/same_rules_drc.py (plain Python 3.9+, no third-party modules)."""
import json
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
# the rule check's command-line program and the Python that can rewrite its board files
CHECK_CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
BOARD_PY = "/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3.9"


def load_design(path=None):
    with open(path or os.path.join(HERE, "design.json")) as f:
        return json.load(f)


def corner_radius(pad):
    """Absolute corner radius in mm of a roundrect pad, 0 for others."""
    if pad["shape"] != "roundrect":
        return 0.0
    if "corner_radius" in pad:
        return float(pad["corner_radius"])
    return float(pad["corner_ratio"]) * min(pad["width"], pad["height"])


def tscircuit_copy(project, dest):
    """Copy a tscircuit project's own files into dest (an empty folder), with its node_modules linked, not copied.
    Leaves out dist/ and the tool's caches, so whatever is run in dest cannot touch the project."""
    project = os.path.abspath(project)
    skip = {"node_modules", "dist", ".tscircuit", ".tscircuit-build-history", ".git"}
    for fn in os.listdir(project):
        if fn in skip:
            continue
        s, d = os.path.join(project, fn), os.path.join(dest, fn)
        if os.path.isdir(s):
            shutil.copytree(s, d, symlinks=True)
        else:
            shutil.copy2(s, d)
    nm = os.path.join(project, "node_modules")
    if not os.path.isdir(nm):
        raise SystemExit("%s has no node_modules: install the project first (npm install)" % project)
    os.symlink(nm, os.path.join(dest, "node_modules"))
    cfg = os.path.join(project, "tscircuit.config.json")
    main = json.load(open(cfg)).get("mainEntrypoint") if os.path.exists(cfg) else None
    return main or "index.circuit.tsx"


def tsci(dest, *args, timeout=1800):
    """Run the project's own tsci in dest; returns (exit code, output, seconds)."""
    import subprocess
    import time
    t0 = time.time()
    r = subprocess.run([os.path.join(dest, "node_modules", ".bin", "tsci")] + list(args), cwd=dest,
                       capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout + r.stderr, time.time() - t0


def tsci_net_name(name):
    """design.json net name -> the name the tscircuit kit uses ('+3V3' -> 'V3V3'; other names unchanged)."""
    n = ("V" + name[1:]) if name.startswith("+") else name
    if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", n):
        raise ValueError("no tscircuit net name for %r" % name)
    return n


def tsci_net_names(design):
    """{tscircuit net name: design.json net name} for every net of design.json."""
    out = {}
    for net in design["nets"]:
        t = tsci_net_name(net["name"])
        if t in out:
            raise ValueError("two nets map to the tscircuit name %s" % t)
        out[t] = net["name"]
    return out


def tsci_pins(part):
    """The tscircuit pin number of each copper pad of a design.json part, in pad order: [(k, pad)].
    A pad whose name is a whole number used once in the part keeps that number; every other pad (letters, or a name
    shared by several pads, such as J1's eight 'SH' pads) gets the next free number after the part's largest, in
    pad order. Non-plated holes have no pin."""
    pads = [p for p in part["pads"] if p["type"] != "np_thru_hole"]
    names = [p["name"] for p in pads]
    own = {n for n in names if n.isdigit() and int(n) > 0 and names.count(n) == 1}
    nxt = max([int(n) for n in own] + [0]) + 1
    out = []
    for p in pads:
        if p["name"] in own:
            out.append((int(p["name"]), p))
        else:
            out.append((nxt, p))
            nxt += 1
    return out


def tsci_pin_map(design):
    """{ref: {tscircuit pin number: design.json pad name}}."""
    return {part["ref"]: {k: p["name"] for k, p in tsci_pins(part)} for part in design["parts"]}


TSCI_SKIP = {"node_modules", "dist", ".tscircuit", ".tscircuit-build-history", ".git", ".claude", ".pcb-timelapse",
             "judge", ".DS_Store"}


def tscircuit_sources_newest(d):
    """Newest modification time of the project's own files (not dist/, node_modules/, tool folders or documents)."""
    newest = 0.0
    for dp, dn, fn in os.walk(d):
        dn[:] = [x for x in dn if x not in TSCI_SKIP]
        for f in fn:
            if not f.endswith((".md", ".pdf", ".png", ".svg", ".txt", ".log", ".DS_Store")):
                newest = max(newest, os.path.getmtime(os.path.join(dp, f)))
    return newest


def tscircuit_main(d):
    cfg = os.path.join(d, "tscircuit.config.json")
    main = json.load(open(cfg)).get("mainEntrypoint") if os.path.exists(cfg) else None
    return main or "index.circuit.tsx"


def tscircuit_circuit_json(d, rebuild=False, say=print):
    """A tscircuit project's built Circuit JSON: its dist/<main>/circuit.json when that is newer than every source
    file of the project; otherwise (or with rebuild) the project's own `tsci build` in a temporary copy (the
    project is not touched; the copy is removed when Python exits). Returns the path."""
    import atexit
    import glob
    import tempfile
    if os.path.isfile(d):
        return d
    stem = re.sub(r"\.circuit\.(tsx|ts|jsx|js)$|\.(tsx|ts)$", "", os.path.basename(tscircuit_main(d)))
    built = os.path.join(d, "dist", stem, "circuit.json")
    if not rebuild and os.path.exists(built):
        if os.path.getmtime(built) >= tscircuit_sources_newest(d):
            say("(reading %s, newer than every source file)" % os.path.relpath(built, d))
            return built
        say("(%s is older than a source file: not used)" % os.path.relpath(built, d))
    tmp = tempfile.mkdtemp(prefix="tsci_build_")
    atexit.register(shutil.rmtree, tmp, True)
    main = tscircuit_copy(d, tmp)
    code, out, dt = tsci(tmp, "build", main)
    say("(built a temporary copy of %s: tsci build exit %d after %.1f s)" % (d, code, dt))
    cands = sorted(glob.glob(os.path.join(tmp, "dist", stem, "circuit.json"))) or \
        sorted(glob.glob(os.path.join(tmp, "dist", "**", "circuit.json"), recursive=True))
    if not cands:
        raise SystemExit("tsci build wrote no circuit.json:\n" + out[-3000:])
    return cands[0]
