"""balancer board: four HY2213 channels for 2S-4S packs, 46.5 x 40.0 mm, 2 layers.

Balance sockets J1 (XH-3), J2 (XH-4), J3 (XH-5) along the top edge.  Each socket pin drops on the top layer to a
via on its bottom-layer bus line under the sockets (B0..B4).  On the left edge the bus lines turn into top-layer
drops down to the row lines: five horizontal bottom-layer lines L0..L4 (B0 at the bottom, B4 at the top).
Channel k sits in the row between line B(k-1) (its minus, below) and line Bk (its plus, above); every pad on a
cell node reaches its line through a short top stub and a via.  Row parts left to right: R 100, C 100 nF,
HY2213, AO3400A, two 120 Ohm 1206 bleed resistors, LED resistor, LED.
Axes: mm, X right, Y up, origin - lower-left corner.
"""
SIZE = (46.5, 40.0)
LAYERS = 2

YP = 36.6                                  # socket pin row
YBUS = [27.0 + 0.9 * i for i in range(5)]  # bus line of B0..B4 under the sockets
XD = [5.0 - 0.9 * i for i in range(5)]     # left-edge drop of B0..B4
LY = [3.0 + 5.5 * i for i in range(5)]     # row line of B0..B4
X0 = 7.2                                   # first part of every row
W = 0.4                                    # cell-node track width

# sockets: pin 1 on the left, 2.5 mm pitch
JX = {"J1": 8.5, "J2": 19.55, "J3": 33.1}
JN = {"J1": 3, "J2": 4, "J3": 5}

# row x positions (offsets from X0)
OX = {"R": 0.0, "C": 1.6, "U": 4.5, "Q": 8.6, "RB1": 11.8, "RB2": 14.2, "RL": 16.2, "D": 17.8}

PLACE = {j: (x, YP, 0) for j, x in JX.items()}
TRACKS = []
VIAS = []

for i in range(5):                       # bus lines, left-edge drops, row lines
    pins = [JX[j] + 2.5 * i for j in JX if i < JN[j]]
    TRACKS.append((f"B{i}", "B", W, [(XD[i], YBUS[i]), (max(pins), YBUS[i])]))
    TRACKS.append((f"B{i}", "F", W, [(XD[i], YBUS[i]), (XD[i], LY[i])]))
    VIAS += [(f"B{i}", XD[i], YBUS[i]), (f"B{i}", XD[i], LY[i])]
    for j in JX:
        if i < JN[j]:
            TRACKS.append((f"B{i}", "F", W, [f"{j}.{i + 1}", (JX[j] + 2.5 * i, YBUS[i])]))
            VIAS.append((f"B{i}", JX[j] + 2.5 * i, YBUS[i]))

ROW_END = {}
for k in range(1, 5):
    yr = LY[k - 1] + 2.75
    lo, hi = f"B{k - 1}", f"B{k}"
    x = {n: X0 + o for n, o in OX.items()}
    rb1, rb2, rl = f"R{2 * k + 3}", f"R{2 * k + 4}", f"R{k + 12}"
    PLACE.update({
        f"R{k}": (x["R"], yr + 0.775, 270),          # pad 1 (cell plus) up, pad 2 (V) at the row centre
        f"C{k}": (x["C"], yr - 0.775, 270),          # pad 1 (V) at the row centre, pad 2 (cell minus) down
        f"U{k}": (x["U"], yr, 0),
        f"Q{k}": (x["Q"], yr, 0),
        rb1: (x["RB1"], yr, 270), rb2: (x["RB2"], yr, 270),
        rl: (x["RL"], yr + 0.775, 270),
        f"D{k}": (x["D"], yr - 0.6, 90),             # pad 2 (anode) up, pad 1 (cathode) down
    })
    TRACKS += [
        (f"V{k}", "F", 0.25, [f"R{k}.2", f"C{k}.1", f"U{k}.2"]),
        (f"BG{k}", "F", 0.25, [f"U{k}.6", f"Q{k}.1"]),
        (f"BL{k}", "F", W, [f"Q{k}.3", (x["Q"] + 1.6, yr), (x["RB1"], yr - 1.0), f"{rb1}.2",
                            f"{rb2}.2", (x["D"] - 0.1, yr - 1.46), f"D{k}.1"]),
        (f"LS{k}", "F", 0.25, [f"{rl}.2", f"D{k}.2"]),
    ]
    for ref, px in ((f"R{k}", x["R"]), (rb1, x["RB1"]), (rb2, x["RB2"]), (rl, x["RL"])):
        TRACKS.append((hi, "F", W, [f"{ref}.1", (px, LY[k])]))
        VIAS.append((hi, px, LY[k]))
    for pad, px in ((f"C{k}.2", x["C"]), (f"U{k}.3", x["U"] - 1.1375), (f"Q{k}.2", x["Q"] - 0.938)):
        TRACKS.append((lo, "F", W, [pad, (px, LY[k - 1])]))
        VIAS.append((lo, px, LY[k - 1]))
for i in range(5):                       # each row line runs from its drop to its last via
    xs = [v[1] for v in VIAS if v[0] == f"B{i}" and abs(v[2] - LY[i]) < 0.01]
    TRACKS.append((f"B{i}", "B", W, [(XD[i], LY[i]), (max(xs), LY[i])]))

EXTRA = [("H1", "MountingHole:MountingHole_3.2mm_M3", 41.5, 4.5, 0),
         ("H2", "MountingHole:MountingHole_3.2mm_M3", 41.5, 20.5, 0)]
OVERHANG = set()

TEXTS = [
    ("balancer 0.1", 33.5, 12.5, "F", 1.0),
    ("2S", JX["J1"] + 2.5, 31.9, "F", 1.0),
    ("3S", JX["J2"] + 3.75, 31.9, "F", 1.0),
    ("4S", JX["J3"] + 5.0, 31.9, "F", 1.0),
] + [(f"{k}", X0 + OX["D"] + 1.4, LY[k - 1] + 2.75, "F", 0.8) for k in range(1, 5)]
