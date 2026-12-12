"""Shared helpers for the kit generators and the referee (plain Python 3.9+, no third-party modules)."""
import json
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)   # round4/
KITS = os.path.join(HERE, "kits")
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
KICAD_PY = "/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3.9"


def load_design(path=None):
    with open(path or os.path.join(HERE, "design.json")) as f:
        return json.load(f)


# ---------------------------------------------------------------- s-expressions

def parse_sexpr(text):
    """Minimal s-expression reader: nested lists of strings (quoted strings unquoted)."""
    out, stack, i, n = [], [], 0, len(text)
    cur = out
    while i < n:
        c = text[i]
        if c == "(":
            stack.append(cur)
            new = []
            cur.append(new)
            cur = new
            i += 1
        elif c == ")":
            cur = stack.pop()
            i += 1
        elif c == '"':
            j, buf = i + 1, []
            while text[j] != '"':
                if text[j] == "\\":
                    j += 1
                buf.append(text[j])
                j += 1
            cur.append("".join(buf))
            i = j + 1
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()":
                j += 1
            cur.append(text[i:j])
            i = j
    return out[0]


def kids(node, name):
    return [k for k in node[1:] if isinstance(k, list) and k and k[0] == name]


def kid(node, name):
    k = kids(node, name)
    return k[0] if k else None


def val(node, name, default=None):
    k = kids(node, name)
    return k[0][1] if k and len(k[0]) > 1 else default


# ---------------------------------------------------------------- footprints

def footprint_groups(design):
    """Group parts that share one land pattern. Returns (names_by_ref, parts_by_name).

    The footprint name is the part's 'package' text up to the first comma or bracket, spaces to underscores.
    Two different land patterns may not end up with the same name."""
    by_name, names = {}, {}
    for p in design["parts"]:
        base = re.split(r"[,(]", p["package"])[0].strip()
        name = re.sub(r"[^A-Za-z0-9.\-]+", "_", base).strip("_")
        key = json.dumps([p["pads"], p["courtyard"], p["body"]], sort_keys=True)
        if name in by_name and by_name[name][0] != key:
            raise SystemExit("two different land patterns would share the footprint name %s" % name)
        by_name.setdefault(name, (key, p))
        names[p["ref"]] = name
    return names, {n: v[1] for n, v in by_name.items()}


def corner_radius(pad):
    """Absolute corner radius in mm of a roundrect pad, 0 for others."""
    if pad["shape"] != "roundrect":
        return 0.0
    if "corner_radius" in pad:
        return float(pad["corner_radius"])
    return float(pad["corner_ratio"]) * min(pad["width"], pad["height"])


# ---------------------------------------------------------------- KiCad boards, never modified

KICAD_FILES = (".kicad_pcb", ".kicad_pro", ".kicad_dru", ".kicad_sch", ".kicad_sym")


def kicad_copy(board, dest):
    """Copy a KiCad board's own files (board, project, rules, schematic, library tables, .pretty libraries) from its
    folder into dest (made here). Returns the copy's board path. Whatever is run on the copy cannot touch the
    original folder."""
    src = os.path.dirname(os.path.abspath(board))
    os.makedirs(dest)
    for fn in os.listdir(src):
        s = os.path.join(src, fn)
        if fn.endswith(KICAD_FILES) or fn in ("fp-lib-table", "sym-lib-table"):
            shutil.copy2(s, dest)
        elif fn.endswith(".pretty") and os.path.isdir(s):
            shutil.copytree(s, os.path.join(dest, fn))
    return os.path.join(dest, os.path.basename(board))


# ---------------------------------------------------------------- tscircuit projects, never modified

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
