"""Board generator: builds modules/<name>/<name>.kicad_pcb from the schematic and modules/<name>/board.py.

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" tools/pcbgen.py modules/<name>            # board + checks
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" tools/pcbgen.py modules/<name> --check    # checks only (the board file is not rewritten)
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" tools/pcbgen.py modules/<name> --sizes    # courtyard sizes
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" tools/pcbgen.py modules/<name> --pads U1 Q2   # pad coordinates
    keys: --all - every DRC item; --unc - list unconnected links; --no-render - skip pictures

Needs the Python that ships with KiCad (module pcbnew).  KiCad must be closed (no ~*.lck).
Table-driven: nothing here is specific to one board.  The board is rebuilt from scratch on every run, so re-running never duplicates anything.

Axes of board.py: millimetres, X to the right, Y up, origin in the lower-left corner of the board.
Rotation as in KiCad (counter-clockwise, top view).  A track point is (x, y) or "U1.7" (pad centre);
when a footprint has several pads with one number - "J1.A4#2" (the 2nd of them, in footprint order).

board.py (only SIZE and PLACE are required):
    SIZE = (40.0, 30.0)                      board width, height
    LAYERS = 2                               2 or 4 (inner layers are ground planes)
    THICKNESS = 1.6                          finished thickness, mm
    COPPER_UM = 35                           outer copper, um (70 for the 40 A boards)
    PLACE = {"U1": (20.0, 15.0, 0)}          top side: x, y, rotation
    BOTTOM = {"TP1": (5.0, 5.0, 0)}          bottom side
    EXTRA = [("H1", "MountingHole:MountingHole_3.2mm_M3", 3.5, 3.5, 0)]   footprints that are not in the schematic
    OVERHANG = {"J1"}                        parts allowed to cross the board edge (connectors)
    OVER_SLOT = {"U1"}                       parts allowed above a slot (isolation slot under an optocoupler)
    CUTOUTS = [(x0, y0, x1, y1)]             slots milled inside the board (mains isolation)
    CLASSES = {"Power": (0.5, ["VIN", "VOUT"])}     net class: track width, nets
    DEFAULT = (0.2, 0.2)                     default track width, clearance
    TRACKS = [("VIN", "F", 0.5, ["J1.1", (10, 12), "C1.1"])]
    VIAS = [("GND", 10.0, 12.0)]             optionally + diameter, drill (default 0.6 / 0.3)
    ZONES = [("GND", "B", None, {})]         copper pour: net, layer F/B/In1/In2, rectangle, list of corner points
                                             or None (whole board),
                                             options clearance, min, gap, spoke, solid (no thermal reliefs)
    KEEPOUTS = [("SLOT", (x0, y0, x1, y1), "*", "tvz")]    rule area: layers ("*" - every copper layer, or a set
                                             like "FB", "FIn1"), bans (t tracks, v vias, z fills, f footprints,
                                             p pads).  Mains creepage areas must use "*".
    TEXTS = [("sw-dc 0.1", 20.0, 2.0, "F", 1.0)]     silkscreen: text, x, y, side F/B, size
    SILK = [("F", 0.2, [(x0, y0), (x1, y1), ...])]   silkscreen polyline (open): side F/B, width, points
    SOLID_PADS = {"Q1.2"}                    pads joined to pours without thermal reliefs
    EDGE = 0.3                               courtyard-to-edge margin for the placement check
"""
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sexp  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, ".."))
LIB = "pcb-modules"
KICAD = r"C:\Program Files\KiCad\10.0"
CLI = os.path.join(KICAD, "bin", "kicad-cli.exe")
KFP = os.path.join(KICAD, "share", "kicad", "footprints")
X0, Y0 = 100.0, 100.0            # board lower-left corner sits at (X0, Y0 + height) in KiCad
MM = pcbnew.FromMM
LAY = {"F": pcbnew.F_Cu, "B": pcbnew.B_Cu, "In1": pcbnew.In1_Cu, "In2": pcbnew.In2_Cu}


class Ctx:
    """One module: paths and its board.py."""

    def __init__(self, prj):
        self.prj = os.path.abspath(prj)
        self.name = os.path.basename(self.prj)
        self.pcb = os.path.join(self.prj, self.name + ".kicad_pcb")
        self.sch = os.path.join(self.prj, self.name + ".kicad_sch")
        self.out = os.path.join(self.prj, "out")
        path = os.path.join(self.prj, "board.py")
        if not os.path.exists(path):
            sys.exit(f"нет {path} — описание платы (см. начало tools/pcbgen.py)")
        spec = importlib.util.spec_from_file_location("board_def", path)
        self.b = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.b)
        self.w, self.h = self.b.SIZE

    def get(self, key, default):
        return getattr(self.b, key, default)

    def K(self, x, y):
        """Board axes -> KiCad coordinates (Y down)."""
        return pcbnew.VECTOR2I(MM(X0 + x), MM(Y0 + self.h - y))

    def E(self, v):
        """KiCad coordinates -> board axes."""
        return pcbnew.ToMM(v.x) - X0, Y0 + self.h - pcbnew.ToMM(v.y)


def keep(obj):
    obj.thisown = 0              # the board owns the object; otherwise SWIG (KiCad 10.0.7) corrupts memory
    return obj


def box(r):
    return [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]


# ---------------------------------------------------------------- netlist from the schematic
def netlist(c):
    out = os.path.join(tempfile.mkdtemp(), c.name + ".net")
    subprocess.run([CLI, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", out, c.sch],
                   check=True, capture_output=True)
    tree = sexp.parse(open(out, encoding="utf-8").read())[0]
    comps = {}
    for cmp_ in sexp.find(sexp.first(tree, "components"), "comp"):
        ref = sexp.unq(sexp.first(cmp_, "ref")[1])
        props = {sexp.unq(sexp.first(p, "name")[1]): sexp.unq(sexp.first(p, "value")[1])
                 for p in sexp.find(cmp_, "property") if sexp.first(p, "value")}
        fp = sexp.first(cmp_, "footprint")
        comps[ref] = {
            "value": sexp.unq(sexp.first(cmp_, "value")[1]),
            "fp": sexp.unq(fp[1]) if fp else "",
            "uuid": sexp.unq(sexp.first(cmp_, "tstamps")[1]),
            "props": props,
            "flags": {sexp.unq(sexp.first(p, "name")[1]) for p in sexp.find(cmp_, "property")},
        }
    nets = {}
    for n in sexp.find(sexp.first(tree, "nets"), "net"):
        name = sexp.unq(sexp.first(n, "name")[1])
        for node in sexp.find(n, "node"):
            nets[(sexp.unq(sexp.first(node, "ref")[1]), sexp.unq(sexp.first(node, "pin")[1]))] = name
    return comps, nets


# ---------------------------------------------------------------- board construction
def stackup(layers, thickness, cu):
    """Stackup as text: the Python API of KiCad 10.0.7 cannot set it.  Dielectrics are nominal - check the JLC
    calculator before ordering (4 layers: JLC04161H-7628 proportions)."""
    cu = cu / 1000.0
    rows = ['(layer "F.SilkS" (type "Top Silk Screen"))', '(layer "F.Paste" (type "Top Solder Paste"))',
            '(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))',
            f'(layer "F.Cu" (type "copper") (thickness {cu:g}))']
    if layers == 2:
        rows.append(f'(layer "dielectric 1" (type "core") (thickness {thickness - 2 * cu - 0.02:.4g}) '
                    '(material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))')
    else:
        inner, pp = 0.0152, 0.2104
        core = thickness - 2 * cu - 2 * inner - 2 * pp - 0.02
        rows += [f'(layer "dielectric 1" (type "prepreg") (thickness {pp}) (material "7628") (epsilon_r 4.4) '
                 '(loss_tangent 0.02))',
                 f'(layer "In1.Cu" (type "copper") (thickness {inner}))',
                 f'(layer "dielectric 2" (type "core") (thickness {core:.4g}) (material "FR4") (epsilon_r 4.6) '
                 '(loss_tangent 0.02))',
                 f'(layer "In2.Cu" (type "copper") (thickness {inner}))',
                 f'(layer "dielectric 3" (type "prepreg") (thickness {pp}) (material "7628") (epsilon_r 4.4) '
                 '(loss_tangent 0.02))']
    rows += [f'(layer "B.Cu" (type "copper") (thickness {cu:g}))',
             '(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))',
             '(layer "B.Paste" (type "Bottom Solder Paste"))', '(layer "B.SilkS" (type "Bottom Silk Screen"))',
             '(copper_finish "HAL lead-free")', '(dielectric_constraints no)']
    return "\t\t(stackup\n" + "".join(f"\t\t\t{r}\n" for r in rows) + "\t\t)\n"


def setup(c, board):
    layers = c.get("LAYERS", 2)
    board.SetCopperLayerCount(layers)
    if layers == 4:
        for layer in (pcbnew.In1_Cu, pcbnew.In2_Cu):       # ground planes: no routing on them
            board.SetLayerType(layer, pcbnew.LT_POWER)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(MM(c.get("THICKNESS", 1.6)))
    # JLCPCB rules (project rule: vias not smaller than 0.6 / 0.3).  Heavy copper needs wider gaps:
    # 2 oz - track / gap from 0.2 mm (jlcpcb.com/capabilities) - set DEFAULT in board.py accordingly.
    heavy = c.get("COPPER_UM", 35) > 35
    ds.m_TrackMinWidth = MM(0.2 if heavy else 0.127)
    ds.m_MinClearance = MM(0.2 if heavy else 0.127)
    ds.m_ViasMinSize = MM(0.6)
    ds.m_ViasMinAnnularWidth = MM(0.15)
    ds.m_MinThroughDrill = MM(0.3)
    ds.m_HoleClearance = MM(0.2)
    ds.m_HoleToHoleMin = MM(0.25)
    ds.m_CopperEdgeClearance = MM(0.3)
    ds.m_SilkClearance = MM(0.0)
    ds.m_MinSilkTextHeight = MM(0.8)
    ds.m_MinSilkTextThickness = MM(0.15)
    ds.m_SolderMaskMinWidth = MM(0.1)
    ds.m_SolderMaskExpansion = 0         # mask opening = pad; JLC adds its own expansion
    w, cl = c.get("DEFAULT", (0.2, 0.2))
    nc = ds.m_NetSettings.GetDefaultNetclass()
    nc.SetTrackWidth(MM(w))
    nc.SetClearance(MM(cl))
    nc.SetViaDiameter(MM(0.6))
    nc.SetViaDrill(MM(0.3))


def netclasses(c, names):
    """Net classes and DRC severities go to the project file (the Python API does not create classes reliably)."""
    path = os.path.join(c.prj, c.name + ".kicad_pro")
    pro = json.load(open(path, encoding="utf-8"))
    w, cl = c.get("DEFAULT", (0.2, 0.2))
    default = {"name": "Default", "clearance": cl, "track_width": w, "via_diameter": 0.6, "via_drill": 0.3,
               "priority": 2147483647, "bus_width": 12, "wire_width": 6, "line_style": 0,
               "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2,
               "microvia_diameter": 0.3, "microvia_drill": 0.1,
               "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)"}
    ns = pro.setdefault("net_settings", {})
    classes, patterns = [default], []
    for i, (cname, (width, nets)) in enumerate(c.get("CLASSES", {}).items()):
        classes.append(dict(default, name=cname, track_width=width, priority=i))
        patterns += [{"netclass": cname, "pattern": names.get(n, n)} for n in nets]
    ns["classes"] = classes
    ns["netclass_patterns"] = patterns
    ns.setdefault("meta", {"version": 4})
    # Library silkscreen overlaps neighbours on dense boards; JLC clips silk by mask and by the edge itself.
    sev = pro.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rule_severities", {})
    for k in ("silk_edge_clearance", "silk_over_copper", "silk_overlap"):
        sev[k] = "ignore"
    json.dump(pro, open(path, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)


def segs(c, board, pts, layer=pcbnew.Edge_Cuts, width=0.05, closed=True):
    for a, b in zip(pts, pts[1:] + pts[:1] if closed else pts[1:]):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(c.K(*a))
        s.SetEnd(c.K(*b))
        s.SetLayer(layer)
        s.SetWidth(MM(width))
        board.Add(keep(s))


def rule_area(c, board, name, pts, layers, bans):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetZoneName(name)
    ls = pcbnew.LSET()
    for lay in layers:
        ls.AddLayer(lay)
    z.SetLayerSet(ls)
    z.SetDoNotAllowTracks("t" in bans)
    z.SetDoNotAllowVias("v" in bans)
    z.SetDoNotAllowZoneFills("z" in bans)
    z.SetDoNotAllowFootprints("f" in bans)
    z.SetDoNotAllowPads("p" in bans)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in pts:
        v = c.K(x, y)
        ol.Append(v.x, v.y)
    board.Add(keep(z))


def text(c, board, s, x, y, side, size):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(c.K(x, y))
    t.SetLayer(pcbnew.F_SilkS if side == "F" else pcbnew.B_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(max(0.15, size * 0.15)))
    t.SetMirrored(side != "F")
    board.Add(keep(t))


def load_fp(fpid):
    lib, name = fpid.split(":")
    path = os.path.join(ROOT, "lib", lib + ".pretty") if lib == LIB else os.path.join(KFP, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        sys.exit(f"нет посадочного места {fpid}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def style_ref(fp, ref):
    fp.SetReference(ref)
    refl = fp.GetField(pcbnew.FIELD_T_REFERENCE)
    refl.SetLayer(pcbnew.F_Fab)
    refl.SetTextSize(pcbnew.VECTOR2I(MM(0.5), MM(0.5)))
    refl.SetTextThickness(MM(0.08))
    refl.SetFPRelativePosition(pcbnew.VECTOR2I(0, 0))
    fp.GetField(pcbnew.FIELD_T_VALUE).SetVisible(False)


def put(c, board, fp, x, y, rot, bottom):
    board.Add(keep(fp))
    fp.SetPosition(c.K(x, y))
    if bottom:
        fp.Flip(c.K(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)


def add_footprint(c, board, ref, comp, nets, netinfo):
    fp = load_fp(comp["fp"])
    style_ref(fp, ref)                       # fields before any Add() into the footprint (SWIG, KiCad 10.0.7)
    fp.SetValue(comp["value"])
    if comp["props"].get("LCSC"):
        f = pcbnew.PCB_FIELD(fp, pcbnew.FIELD_T_USER, "LCSC")
        f.SetText(comp["props"]["LCSC"])
        f.SetVisible(False)
        f.SetLayer(pcbnew.F_Fab)
        fp.Add(keep(f))
    fp.SetPath(pcbnew.KIID_PATH("/" + comp["uuid"]))
    fp.SetSheetname("/")
    fp.SetSheetfile(c.name + ".kicad_sch")
    if "exclude_from_bom" in comp["flags"]:          # as in the schematic: pads, headers, jumpers - not assembled
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    if "dnp" in comp["flags"]:
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_DNP)
    solid = c.get("SOLID_PADS", set())
    for p in fp.Pads():
        net = nets.get((ref, p.GetNumber()))
        if net:
            p.SetNet(netinfo[net])
        if f"{ref}.{p.GetNumber()}" in solid:
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    top, bottom = c.get("PLACE", {}), c.get("BOTTOM", {})
    x, y, rot = (top[ref] if ref in top else bottom[ref])[:3]
    put(c, board, fp, x, y, rot, ref in bottom)


def pad_xy(c, board):
    """Pad centres by "REF.PAD"; repeated pad numbers also get "REF.PAD#n"; the plain name is then ambiguous."""
    xy, many = {}, {}
    for fp in board.Footprints():
        for p in fp.Pads():
            key = f"{fp.GetReference()}.{p.GetNumber()}"
            pos = c.E(p.GetPosition())
            lst = many.setdefault(key, [])
            if all(math.hypot(pos[0] - q[0], pos[1] - q[1]) > 1e-3 for q in lst):
                lst.append(pos)
    for key, lst in many.items():
        if len(lst) == 1:
            xy[key] = lst[0]
        else:
            xy[key] = None                   # ambiguous: must be addressed as "REF.PAD#n"
            for i, pos in enumerate(lst):
                xy[f"{key}#{i + 1}"] = pos
    return xy


def find_net(board, name):
    n = board.FindNet("/" + name) or board.FindNet(name)
    if n is None:
        sys.exit(f"нет цепи {name}")
    return n


def add_copper(c, board):
    xy = pad_xy(c, board)

    def pt(p):
        if isinstance(p, str):
            if p not in xy:
                sys.exit(f"нет площадки {p}")
            if xy[p] is None:
                sys.exit(f"у {p} несколько площадок с этим номером — укажите {p}#1, {p}#2 … (pcbgen.py … --pads)")
            return xy[p]
        return p

    nt = 0
    for name, layer, w, pts in c.get("TRACKS", []):
        pts = [pt(p) for p in pts]
        for a, b in zip(pts, pts[1:]):
            if math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-4:
                continue
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(c.K(*a))
            t.SetEnd(c.K(*b))
            t.SetWidth(MM(w))
            t.SetLayer(LAY[layer])
            t.SetNet(find_net(board, name))
            board.Add(keep(t))
            nt += 1
    vias = c.get("VIAS", [])
    for v_ in vias:
        name, x, y = v_[:3]
        d = v_[3] if len(v_) > 3 else 0.6
        dr = v_[4] if len(v_) > 4 else 0.3
        v = pcbnew.PCB_VIA(board)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetPosition(c.K(x, y))
        v.SetWidth(pcbnew.F_Cu, MM(d))
        v.SetDrill(MM(dr))
        v.SetNet(find_net(board, name))
        board.Add(keep(v))
    for i, (name, layer, r, opt) in enumerate(c.get("ZONES", [])):
        z = pcbnew.ZONE(board)
        z.SetLayer(LAY[layer])
        z.SetNet(find_net(board, name))
        z.SetZoneName(f"{name}_{layer}_{i + 1}")
        z.SetLocalClearance(MM(opt.get("clearance", 0.25)))
        z.SetMinThickness(MM(opt.get("min", 0.2)))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if opt.get("solid") else pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(MM(opt.get("gap", 0.25)))
        z.SetThermalReliefSpokeWidth(MM(opt.get("spoke", 0.3)))
        z.SetAssignedPriority(opt.get("priority", 0))
        ol = z.Outline()
        ol.NewOutline()
        r = r or (0, 0, c.w, c.h)
        for x, y in (r if isinstance(r[0], (tuple, list)) else box(r)):
            v = c.K(x, y)
            ol.Append(v.x, v.y)
        board.Add(keep(z))
    return nt, len(vias)


def build(c):
    os.makedirs(c.out, exist_ok=True)
    comps, nets = netlist(c)                 # first: if the schematic cannot be read, the old board stays
    if os.path.exists(c.pcb):
        bak = os.path.join(c.out, "_backup", time.strftime("%Y-%m-%d_%H%M%S"))
        os.makedirs(bak, exist_ok=True)
        for f in (c.name + ".kicad_pcb", c.name + ".kicad_pro"):
            shutil.copy2(os.path.join(c.prj, f), bak)
        os.remove(c.pcb)                     # a fresh board: deleting objects through SWIG corrupts memory
    board = pcbnew.NewBoard(c.pcb)
    setup(c, board)
    netinfo = {}
    for name in sorted(set(nets.values())):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(keep(ni))
        netinfo[name] = ni
    segs(c, board, box((0, 0, c.w, c.h)))
    for r in c.get("CUTOUTS", []):
        segs(c, board, box(r))
    top, bottom = c.get("PLACE", {}), c.get("BOTTOM", {})
    both = set(top) & set(bottom)
    if both:
        sys.exit(f"и в PLACE, и в BOTTOM: {sorted(both)}")
    want = sorted(r for r in comps if not r.startswith("#") and comps[r]["fp"])
    missing = [r for r in want if r not in top and r not in bottom]
    if missing:
        sys.exit("нет в board.py (PLACE / BOTTOM): " + ", ".join(missing) + " — размеры: pcbgen.py … --sizes")
    extra = (set(top) | set(bottom)) - set(want)
    if extra:
        sys.exit(f"в схеме нет: {sorted(extra)}")
    for ref in want:
        add_footprint(c, board, ref, comps[ref], nets, netinfo)
    for ref, fpid, x, y, rot in c.get("EXTRA", []):
        fp = load_fp(fpid)
        style_ref(fp, ref)
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM
                         | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        put(c, board, fp, x, y, rot, False)
    cu = [pcbnew.F_Cu, pcbnew.B_Cu] + ([pcbnew.In1_Cu, pcbnew.In2_Cu] if c.get("LAYERS", 2) == 4 else [])
    for name, r, layers, bans in c.get("KEEPOUTS", []):
        if layers == "*":
            lays = cu
        else:
            keys = re.findall(r"In\d|F|B", layers)
            if "".join(keys) != layers.replace(" ", "") or any(k not in LAY for k in keys):
                sys.exit(f"KEEPOUTS {name}: слои «{layers}» не разобраны (F, B, In1, In2 или *)")
            lays = [LAY[k] for k in keys]
            if "z" in bans and len(lays) < len(cu):
                print(f"ВНИМАНИЕ: запрет {name} закрывает не все слои меди ({layers}) — заливки остальных слоёв "
                      f"пройдут под ним; для сетевых зазоров ставьте \"*\"")
        rule_area(c, board, name, box(r), lays, bans)
    for s, x, y, side, size in c.get("TEXTS", []):
        text(c, board, s, x, y, side, size)
    for side, width, pts in c.get("SILK", []):
        segs(c, board, pts, pcbnew.F_SilkS if side == "F" else pcbnew.B_SilkS, width, closed=False)
    nt, nv = add_copper(c, board)
    board.SetModified()
    pcbnew.SaveBoard(c.pcb, board)
    txt = open(c.pcb, encoding="utf-8").read()
    if "(stackup" not in txt:
        txt = txt.replace("\t(setup\n", "\t(setup\n" + stackup(c.get("LAYERS", 2), c.get("THICKNESS", 1.6),
                                                             c.get("COPPER_UM", 35)), 1)
        open(c.pcb, "w", encoding="utf-8", newline="\n").write(txt)
    # class patterns use the real net names: local nets carry "/", power and global nets do not
    names = {n.lstrip("/"): n for n in netinfo}
    lost = sorted(n for _, nets_ in c.get("CLASSES", {}).values() for n in nets_ if n not in names)
    if lost:
        sys.exit(f"CLASSES: нет цепей {lost}")
    netclasses(c, names)
    print(f"Записано: {c.pcb}; деталей {len(want)} + {len(c.get('EXTRA', []))} вне схемы, цепей {len(netinfo)}, "
          f"отрезков дорожек {nt}, переходных {nv}, заливок {len(c.get('ZONES', []))}")


# ---------------------------------------------------------------- checks
def courtyard(c, fp):
    """Courtyard bounding box in board axes (by the outline drawn on F.CrtYd / B.CrtYd), None if absent."""
    xs, ys = [], []
    for g in fp.GraphicalItems():
        if g.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            bb = g.GetBoundingBox()
            for v in (bb.GetOrigin(), bb.GetEnd()):
                x, y = c.E(v)
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    return round(min(xs), 3), round(min(ys), 3), round(max(xs), 3), round(max(ys), 3)


def overlap(a, b, eps=0.06):          # courtyard boxes include the 0.05 mm line width
    return min(a[2], b[2]) - max(a[0], b[0]) > eps and min(a[3], b[3]) - max(a[1], b[1]) > eps


def check_place(c, board):
    edge = c.get("EDGE", 0.3)
    over = c.get("OVERHANG", set())
    rects, bad = [], []
    for fp in board.Footprints():
        ref = fp.GetReference()
        r = courtyard(c, fp)
        if r is None:
            continue
        tht = any(p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH for p in fp.Pads())
        rects.append((ref, fp.GetLayer(), r, tht))
        if ref not in over and (r[0] < edge or r[1] < edge or r[2] > c.w - edge or r[3] > c.h - edge):
            bad.append(f"{ref}: зона детали {r} ближе {edge} мм к краю платы {c.w} × {c.h}")
        for k in c.get("CUTOUTS", []):
            if overlap(r, k) and ref not in c.get("OVER_SLOT", set()):
                bad.append(f"{ref}: зона детали {r} над прорезью {k}")
    for i, (ra, la, a, ta) in enumerate(rects):
        for rb, lb, b, tb in rects[i + 1:]:
            if not overlap(a, b):
                continue
            if la == lb:
                bad.append(f"{ra} и {rb}: зоны деталей пересекаются ({a} и {b})")
            elif ta or tb:                   # through-hole pins and their solder come out on the other side
                bad.append(f"{ra} и {rb}: выводная деталь над деталью другой стороны ({a} и {b})")
    print("Расстановка (зоны деталей, край платы, прорези): "
          + ("замечаний нет" if not bad else "\n  " + "\n  ".join(bad)))
    return bad


def drc(c, refill=True):
    out = os.path.join(tempfile.mkdtemp(), "drc.json")
    cmd = [CLI, "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity", "--units", "mm"]
    if refill:
        cmd += ["--refill-zones", "--save-board"]
    subprocess.run(cmd + ["-o", out, c.pcb], capture_output=True)
    rep = json.load(open(out, encoding="utf-8"))
    vio, unc, par = rep.get("violations", []), rep.get("unconnected_items", []), rep.get("schematic_parity", [])
    print(f"DRC: нарушений {len(vio)}, неразведённых связей {len(unc)}, расхождений со схемой {len(par)}")

    def pos(i):
        p = i.get("pos", {})
        return f"({p.get('x', 0) - X0:.2f}; {Y0 + c.h - p.get('y', 0):.2f})"

    limit = 400 if "--all" in sys.argv else 40
    for v in (vio + par)[:limit]:
        items = " | ".join(f"{i.get('description', '')} {pos(i)}" for i in v.get("items", []))
        print(f"  [{v.get('severity')}] {v.get('type')}: {v.get('description')} — {items}")
    if len(vio) + len(par) > limit:
        print(f"  … ещё {len(vio) + len(par) - limit} (ключ --all)")
    if "--unc" in sys.argv:
        for u in unc:
            items = " | ".join(f"{i.get('description', '')} {pos(i)}" for i in u.get("items", []))
            print(f"  [не разведено] {items}")
    shutil.copy2(out, os.path.join(c.out, "_check", "drc.json"))
    return len(vio) + len(par), len(unc)


def render(c):
    fail = 0
    for side in ("top", "bottom"):
        out = os.path.join(c.out, f"{c.name}-3d-{side}.png")
        r = subprocess.run([CLI, "pcb", "render", "--quality", "high", "--width", "1600", "--height", "1200",
                            "--background", "opaque", "--side", side, "-o", out, c.pcb],
                           capture_output=True, text=True)
        print(f"3D: {out}" + ("" if r.returncode == 0 else f" — ошибка: {(r.stderr or r.stdout).strip()[-300:]}"))
        fail += r.returncode != 0
    out = os.path.join(c.out, c.name + "-layers.pdf")
    layers = "F.Cu,B.Cu,F.SilkS,B.SilkS,Edge.Cuts" + (",In1.Cu,In2.Cu" if c.get("LAYERS", 2) == 4 else "")
    r = subprocess.run([CLI, "pcb", "export", "pdf", "--mode-multipage", "--layers", layers,
                        "--common-layers", "Edge.Cuts", "-o", out, c.pcb], capture_output=True, text=True)
    print(f"Слои: {out}" + ("" if r.returncode == 0 else f" — ошибка: {(r.stderr or r.stdout).strip()[-300:]}"))
    return fail + (r.returncode != 0)


def sizes(c):
    """Courtyard size of every footprint of the schematic at rotation 0 - a help for writing PLACE."""
    comps, _ = netlist(c)
    board = pcbnew.NewBoard(os.path.join(tempfile.mkdtemp(), "sizes.kicad_pcb"))
    print("деталь     ширина × высота   от начала посадочного места (влево, вниз, вправо, вверх)   посадочное место")
    for ref in sorted(comps, key=lambda r: (r.rstrip("0123456789"), int("0" + r[len(r.rstrip("0123456789")):]))):
        if ref.startswith("#") or not comps[ref]["fp"]:
            continue
        fp = load_fp(comps[ref]["fp"])
        board.Add(keep(fp))
        fp.SetPosition(c.K(0, 0))
        r = courtyard(c, fp)
        if r is None:
            print(f"{ref:8} нет зоны детали                                                   {comps[ref]['fp']}")
            continue
        print(f"{ref:8} {r[2] - r[0]:6.2f} × {r[3] - r[1]:5.2f}    {r[0]:6.2f} {r[1]:6.2f} {r[2]:6.2f} {r[3]:6.2f}"
              f"                          {comps[ref]['fp'].split(':')[1]}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    c = Ctx(args[0])
    locks = [f for f in os.listdir(c.prj) if f.startswith("~") and f.endswith(".lck")]
    if locks:
        sys.exit(f"KiCad открыт ({locks[0]}) — закройте проект и повторите")
    if "--sizes" in sys.argv:
        sizes(c)
        return 0
    if "--pads" in sys.argv:
        b = pcbnew.LoadBoard(c.pcb)
        for k, (x, y) in sorted((k, v or (None, None)) for k, v in pad_xy(c, b).items()):
            if k.split(".")[0] in args[1:] and (x, y) != (None, None):
                print(f"{k:10} x={x:8.3f} y={y:8.3f}")
        return 0
    os.makedirs(os.path.join(c.out, "_check"), exist_ok=True)
    if "--check" not in sys.argv:
        build(c)
    board = pcbnew.LoadBoard(c.pcb)
    bad = len(check_place(c, board))
    vio, unc = drc(c, refill="--check" not in sys.argv)      # --check leaves the board file untouched
    pics = render(c) if "--no-render" not in sys.argv else 0
    print("ИТОГ: " + ("замечаний нет" if not (bad or vio or unc or pics)
                      else f"расстановка {bad}, DRC {vio}, не разведено {unc}, ошибок вывода картинок {pics}"))
    return 1 if bad or vio or unc or pics else 0


if __name__ == "__main__":
    sys.exit(main())
