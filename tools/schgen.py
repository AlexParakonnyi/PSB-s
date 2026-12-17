"""Schematic generator: modules/<name>/module.py -> modules/<name>/<name>.kicad_sch.

    python tools/schgen.py modules/buck-boost            # write the schematic (KiCad must be closed)
    python tools/schgen.py modules/buck-boost --check    # + netlist compare and ERC through kicad-cli
    python tools/schgen.py modules/buck-boost --pdf      # + out/<name>-schematic.pdf

The whole schematic is the PARTS table of module.py (see tools/kit.py).  Connections are net labels on short
pin stubs, so the table is the netlist; --check compares it with what KiCad sees.

On first run the project scaffolding is created next to module.py: <name>.kicad_pro, sym-lib-table and
fp-lib-table pointing at the shared library ../../lib/pcb-modules.* (so a module lives exactly two levels deep).
"""
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sexp  # noqa: E402
from kit import LIB  # noqa: E402

ROOT_DIR = os.path.abspath(os.path.join(HERE, ".."))
KICAD = r"C:\Program Files\KiCad\10.0"
KLIB = os.path.join(KICAD, "share", "kicad", "symbols")
CLI = os.path.join(KICAD, "bin", "kicad-cli.exe")
NS_BASE = uuid.UUID("6f1d4c1e-7a51-4c0e-9b54-c0000000c001")
G = 1.27

SYM_TABLE = ('(sym_lib_table\n  (version 7)\n  (lib (name "pcb-modules")(type "KiCad")'
             '(uri "${KIPRJMOD}/../../lib/pcb-modules.kicad_sym")(options "")(descr "PCB-Modules: shared symbols"))\n)\n')
FP_TABLE = ('(fp_lib_table\n  (version 7)\n  (lib (name "pcb-modules")(type "KiCad")'
            '(uri "${KIPRJMOD}/../../lib/pcb-modules.pretty")(options "")(descr "PCB-Modules: shared footprints"))\n)\n')


def load_module(path):
    spec = importlib.util.spec_from_file_location("module_def", os.path.join(path, "module.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_symbol(lib_id, cache={}):
    lib, name = lib_id.split(":")
    if lib not in cache:
        path = (os.path.join(ROOT_DIR, "lib", lib + ".kicad_sym") if lib == LIB
                else os.path.join(KLIB, lib + ".kicad_sym"))
        cache[lib] = sexp.lib_symbols(path)
    sym = list(sexp.flatten(cache[lib], name))
    sym[1] = sexp.q(lib_id)
    return sym


def rot(dx, dy, a):
    """Rotate on screen (Y down) counter-clockwise by a degrees."""
    c_, s = round(math.cos(math.radians(a))), round(math.sin(math.radians(a)))
    return dx * c_ + dy * s, -dx * s + dy * c_


def fnum(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def prop(name, value, x, y, hide=False, angle=0, justify=None):
    eff = "(effects (font (size 1.27 1.27))" + (f" (justify {justify})" if justify else "") + ")"
    return (f'\t\t(property {sexp.q(name)} {sexp.q(value)} (at {fnum(x)} {fnum(y)} {angle})'
            + (" (hide yes)" if hide else "") + f" {eff})\n")


def build(m):
    ns = uuid.uuid5(NS_BASE, m.NAME)
    root = str(uuid.uuid5(ns, "root"))

    def uid(*key):
        return str(uuid.uuid5(ns, "/".join(map(str, key))))

    out = []
    libs = {}
    nets = {}                      # net -> [(ref, pin)]
    named = set()                  # nets that carry a label on the sheet
    points = {}                    # connection point -> net (guards against accidental touches)
    for ref, lib_id, value, fp, lcsc, gx, gy, angle, pinmap, extra in m.PARTS:
        sym = libs.setdefault(lib_id, load_symbol(lib_id))
        x, y = gx * G, gy * G
        pins = sexp.pins(sym)
        missing = {p[0] for p in pins} - set(pinmap)
        assert not missing, f"{ref}: no net for pins {sorted(missing)}"
        extra_pins = set(pinmap) - {p[0] for p in pins}
        assert not extra_pins, f"{ref}: symbol has no pins {sorted(extra_pins)}"
        top = y + min(rot(p[2], -p[3], angle)[1] for p in pins)
        pa = 90 if angle in (90, 270) else 0
        if "ref_at" in extra:
            (rx, ry, rj), (vx, vy, vj) = extra["ref_at"], extra["val_at"]
            rx, ry, vx, vy = x + rx, y + ry, x + vx, y + vy
        elif extra.get("side"):
            rx, ry, rj, vx, vy, vj = x + 2.0, y - 1.0, "left", x + 2.0, y + 1.0, "left"
            pa = 0
        else:
            rx, ry, rj, vx, vy, vj = x - 0.6, top - 3.2, "right", x + 0.6, top - 3.2, "left"
            if pa:
                rj, vj = vj, rj
        power = ref.startswith("#")
        bom = extra.get("bom", True)
        dnp = extra.get("dnp", False)
        s = (f'\t(symbol (lib_id {sexp.q(lib_id)}) (at {fnum(x)} {fnum(y)} {angle}) (unit 1)\n'
             f'\t\t(exclude_from_sim no) (in_bom {"yes" if bom else "no"}) (on_board yes) '
             f'(dnp {"yes" if dnp else "no"})\n'
             f'\t\t(uuid {sexp.q(uid("sym", ref))})\n')
        fa = 0 if extra.get("side") else pa
        s += prop("Reference", ref, rx, ry, hide=power, angle=fa, justify=rj)
        s += prop("Value", value, vx, vy, hide=power or extra.get("hide_val", False), angle=fa, justify=vj)
        s += prop("Footprint", fp, x, y, hide=True)
        s += prop("Datasheet", extra.get("datasheet", ""), x, y, hide=True)
        s += prop("Description", "", x, y, hide=True)
        if lcsc:
            s += prop("LCSC", lcsc, x, y, hide=True)
        s += (f'\t\t(instances (project {sexp.q(m.NAME)} (path {sexp.q("/" + root)} '
              f'(reference {sexp.q(ref)}) (unit 1))))\n\t)\n')
        out.append(s)
        done = set()
        for num, pname, px, py, pang, ptype, unit in pins:
            net = pinmap[num]
            ex, ey = rot(px, -py, angle)
            ex, ey = x + ex, y + ey
            key = (round(ex, 3), round(ey, 3))
            if net == "NC":
                if key not in done:
                    out.append(f'\t(no_connect (at {fnum(ex)} {fnum(ey)}) (uuid {sexp.q(uid("nc", ref, num))}))\n')
                done.add(key)
                continue
            show = not net.endswith("*")
            net = net.rstrip("*")
            nets.setdefault(net, []).append((ref, num))
            ox, oy = rot(-round(math.cos(math.radians(pang))), round(math.sin(math.radians(pang))), angle)
            lx, ly = ex + ox * 2 * G, ey + oy * 2 * G
            for pt in (key, (round(lx, 3), round(ly, 3))):
                other = points.setdefault(pt, (net, ref))
                assert other[0] == net, f"{ref}.{num} ({net}) touches net {other[0]} ({other[1]}) at {pt}"
            if key in done:              # stacked pins in one point (GND) share one stub
                continue
            done.add(key)
            out.append(f'\t(wire (pts (xy {fnum(ex)} {fnum(ey)}) (xy {fnum(lx)} {fnum(ly)})) '
                       f'(stroke (width 0) (type default)) (uuid {sexp.q(uid("w", ref, num))}))\n')
            if show:
                named.add(net)
                la, just = {(1, 0): (0, "left"), (-1, 0): (180, "right"), (0, -1): (90, "left"),
                            (0, 1): (270, "right")}[(round(ox), round(oy))]
                out.append(f'\t(label {sexp.q(net)} (at {fnum(lx)} {fnum(ly)} {la}) '
                           f'(effects (font (size 1.27 1.27)) (justify {just} bottom)) '
                           f'(uuid {sexp.q(uid("l", ref, num))}))\n')
    for i, (gx, gy, size, text) in enumerate(getattr(m, "NOTES", [])):
        esc = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        out.append(f'\t(text "{esc}" (exclude_from_sim no) (at {fnum(gx * G)} {fnum(gy * G)} 0) '
                   f'(effects (font (size {size} {size})) (justify left top)) (uuid {sexp.q(uid("t", i))}))\n')
    head = (f'(kicad_sch\n\t(version 20250610)\n\t(generator "pcb_modules_schgen")\n\t(generator_version "10.0")\n'
            f'\t(uuid {sexp.q(root)})\n\t(paper {sexp.q(getattr(m, "PAPER", "A4"))})\n'
            f'\t(title_block\n\t\t(title {sexp.q(m.TITLE)})\n'
            f'\t\t(date {sexp.q(m.DATE)})\n\t\t(rev {sexp.q(m.REV)})\n'
            '\t\t(comment 1 "Генерируется tools/schgen.py из module.py — правки вносить в module.py")\n'
            f'\t\t(comment 2 {sexp.q(getattr(m, "SOURCE", ""))})\n\t)\n')
    lib_block = "\t(lib_symbols\n" + "\n".join(sexp.dump(s, 2) for s in libs.values()) + "\n\t)\n"
    tail = '\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)\n'
    return head + lib_block + "".join(out) + tail, nets, named


def scaffold(prj, name):
    """Project files a module needs besides the schematic; existing files are left alone."""
    files = {
        name + ".kicad_pro": json.dumps({"meta": {"filename": name + ".kicad_pro", "version": 3}}, indent=2) + "\n",
        "sym-lib-table": SYM_TABLE,
        "fp-lib-table": FP_TABLE,
    }
    for fn, text in files.items():
        p = os.path.join(prj, fn)
        if not os.path.exists(p):
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print("создан", p)


def check(prj, sch, nets, named):
    tmp = os.path.join(prj, "out", "_check")
    os.makedirs(tmp, exist_ok=True)
    net_file = os.path.join(tmp, "netlist.xml")
    subprocess.run([CLI, "sch", "export", "netlist", "--format", "kicadxml", "-o", net_file, sch],
                   check=True, capture_output=True)
    xml = open(net_file, encoding="utf-8").read()
    got = {}
    for mt in re.finditer(r'<net code="\d+" name="([^"]*)"[^>]*>(.*?)</net>', xml, re.S):
        got[mt.group(1).lstrip("/")] = sorted(set(re.findall(r'<node ref="([^"]+)" pin="([^"]+)"', mt.group(2))))
    want = {n: sorted(set(p for p in v if not p[0].startswith("#"))) for n, v in nets.items()}
    ok = True
    got_sets = {tuple(v) for v in got.values()}
    for n in sorted(set(want) - named):
        if tuple(want[n]) not in got_sets:
            ok = False
            print(f"РАСХОЖДЕНИЕ {n} (без подписи): по таблице {want[n]} — такой цепи в KiCad нет")
    for n in sorted(named | {g for g in got if not g.startswith(("Net-(", "unconnected-"))}):
        if want.get(n) != got.get(n):
            ok = False
            print(f"РАСХОЖДЕНИЕ {n}: по таблице {want.get(n)}, в KiCad {got.get(n)}")
    print(f"Список цепей: {len(want)} цепей, " + ("совпал с таблицей" if ok else "НЕ совпал"))
    erc_file = os.path.join(tmp, "erc.json")
    subprocess.run([CLI, "sch", "erc", "--format", "json", "--severity-all", "-o", erc_file, sch],
                   capture_output=True)
    rep = json.load(open(erc_file, encoding="utf-8"))
    viol = [v for sh in rep.get("sheets", []) for v in sh.get("violations", [])]
    errors = sum(v["severity"] == "error" for v in viol)
    print(f"ERC: {errors} ошибок, {sum(v['severity'] == 'warning' for v in viol)} предупреждений")
    for v in viol:
        items = "; ".join(i.get("description", "") for i in v.get("items", []))
        print(f"  [{v['severity']}] {v['type']}: {v['description']} — {items}")
    return ok and not errors


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    prj = os.path.abspath(args[0])
    m = load_module(prj)
    lock = [f for f in os.listdir(prj) if f.startswith("~") and f.endswith(".lck")]
    if lock:
        sys.exit(f"KiCad открыт ({lock[0]}) — закройте проект и повторите")
    scaffold(prj, m.NAME)
    sch = os.path.join(prj, m.NAME + ".kicad_sch")
    text, nets, named = build(m)
    with open(sch, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    real = [p for p in m.PARTS if not p[0].startswith("#")]
    in_bom = [p for p in real if p[9].get("bom", True)]
    no_lcsc = [p[0] for p in in_bom if not p[4]]
    assert not no_lcsc, f"нет номера LCSC: {no_lcsc}"
    print(f"{sch}: {len(m.PARTS)} символов, {len(in_bom)} деталей в BOM, {len(nets)} цепей")
    ok = True
    if "--check" in argv:
        ok = check(prj, sch, nets, named)
    if "--pdf" in argv:
        pdf = os.path.join(prj, "out", m.NAME + "-schematic.pdf")
        os.makedirs(os.path.dirname(pdf), exist_ok=True)
        subprocess.run([CLI, "sch", "export", "pdf", "-o", pdf, sch], check=True, capture_output=True)
        print("PDF:", pdf)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
