"""buck-boost board: TPS63802 with its inductor and capacitors, 16.0 x 14.6 mm, 2 layers (bottom - ground, top - ground pour around the parts).

The power block (U1, L1, C1, C2) repeats the routed 3.3 V stage of an earlier board of the author:
inductor right at pins 9 / 7, Cin above pin 10, Cout below pin 6, ground via between the pin rows.
Axes: mm, X right, Y up, origin - lower-left corner.  J1 (VIN, GND, EN) on the top edge, J2 (VOUT, GND, PG) on the
bottom edge, pin 1 of both on the right.
"""
SIZE = (16.0, 14.6)
LAYERS = 2
UX, UY = 10.0, 7.5

PLACE = {
    "U1": (UX, UY, 0),
    "L1": (UX + 2.5, UY, 270),              # pad 1 (SW1) up, at pin 9; pad 2 (SW2) down, at pin 7
    "C1": (UX + 0.425, UY + 2.25, 180),     # Cin: VIN pad right above pin 10
    "C2": (UX + 0.425, UY - 2.25, 180),     # Cout: VOUT pad right below pin 6
    "C3": (13.45, UY - 2.25, 0),             # second Cout: VOUT pad next to C2
    "J1": (13.5, 12.4, 270),                # pins at x 13.5 (VIN), 10.96 (GND), 8.42 (EN)
    "J2": (13.5, 2.2, 270),                 # pins at x 13.5 (VOUT), 10.96 (GND), 8.42 (PG)
    "R1": (7.41, 5.5, 90),                  # 510k: VOUT pad down, FB pad up
    "R2": (6.9, 7.0, 180),                  # 91k: FB pad right (to pin 4), GND left
    "R3": (6.9, 8.0, 180),                  # 150k: FB pad right, FB_5V left
    "JP1": (4.0, 8.0, 180),                 # 5 V select: FB_5V right, GND left
    "R4": (7.3, 9.6, 0),                    # 1M EN pull-up: VIN left, EN right
}

CLASSES = {"Power": (0.5, ["VIN", "VOUT", "SW1", "SW2"])}

TRACKS = [
    # input: connector -> Cin -> pin 10
    ("VIN", "F", 0.6, ["J1.1", (13.5, 10.6), (12.65, 9.75), "C1.1"]),
    ("VIN", "F", 0.4, ["C1.1", (10.95, 8.9)]),
    ("VIN", "F", 0.25, [(10.95, 8.9), "U1.10"]),
    # switch nodes: as short as the pads allow
    ("SW1", "F", 0.25, ["U1.9", (11.4, 8.0), (11.8, 8.4)]),
    ("SW2", "F", 0.25, ["U1.7", (11.4, 7.0), (11.8, 6.6)]),
    # output: pin 6 -> Cout -> second Cout -> connector
    ("VOUT", "F", 0.3, ["U1.6", (11.05, 6.1), "C2.1"]),
    ("VOUT", "F", 0.6, ["C2.1", "C3.1"]),
    ("VOUT", "F", 0.6, ["C3.1", (12.675, 4.0), (13.5, 3.0), "J2.1"]),
    # feedback: top of the divider is taken from the output capacitor, routed below Cout (away from L1)
    ("VOUT", "F", 0.15, ["C2.1", (11.2, 3.6), (8.0, 3.6), (7.41, 4.19), "R1.1"]),
    ("FB", "F", 0.15, ["U1.4", "R2.1"]),
    ("FB", "F", 0.15, ["R1.2", "R2.1", "R3.1"]),
    ("FB_5V", "F", 0.2, ["R3.2", "JP1.1"]),
    # ground: pins 2, 3, 8 bridged between the pin rows; a top-layer spine between the rows joins them straight
    # to the ground pads of Cin and Cout (hot loops close on the top layer), two vias behind each capacitor
    ("GND", "F", 0.25, ["U1.2", "U1.3", "U1.8"]),
    ("GND", "F", 0.25, [(9.65, 7.5), (9.65, 7.75)]),
    ("GND", "F", 0.4, [(9.85, 9.75), (9.85, 5.25)]),
    ("GND", "F", 0.4, [(9.2, 10.7), (9.2, 9.75)]),
    ("GND", "F", 0.4, [(10.1, 10.7), (9.85, 10.45), (9.85, 9.75)]),
    ("GND", "F", 0.4, [(9.2, 4.3), (9.2, 5.25)]),
    ("GND", "F", 0.4, [(10.1, 4.3), (9.85, 4.55), (9.85, 5.25)]),
    ("GND", "F", 0.4, ["C3.2", (15.0, 5.25)]),
    ("GND", "F", 0.2, ["R2.2", (5.6, 6.9)]),
    ("GND", "F", 0.2, ["JP1.2", (3.35, 6.6)]),
    # enable: connector pin -> pin 1, pull-up to VIN (VIN reaches R4 along the top edge on the bottom layer)
    ("EN", "F", 0.2, ["J1.3", (8.42, 9.18), "U1.1"]),
    ("EN", "F", 0.2, ["R4.2", (8.42, 9.6)]),
    ("VIN", "B", 0.2, ["J1.1", (13.5, 13.8), (6.0, 13.8), (6.0, 9.6)]),
    ("VIN", "F", 0.2, [(6.0, 9.6), "R4.1"]),
    # power good: via next to pin 5, straight down on the bottom layer to the connector
    ("PG", "F", 0.2, ["U1.5", (8.25, 6.4)]),
    ("PG", "B", 0.2, [(8.25, 6.4), (8.25, 2.6), "J2.3"]),
]
VIAS = [
    ("GND", 9.65, 7.75), ("GND", 9.2, 10.7), ("GND", 10.1, 10.7), ("GND", 9.2, 4.3), ("GND", 10.1, 4.3),
    ("GND", 15.0, 5.25),
    ("GND", 5.6, 6.9), ("GND", 3.35, 6.6),
    ("VIN", 6.0, 9.6), ("PG", 8.25, 6.4),
]
ZONES = [("GND", "B", None, {}), ("GND", "F", None, {"solid": True})]
SOLID_PADS = {"J1.2", "J2.2"}
TEXTS = [
    ("buck-boost 0.1", 8.0, 8.4, "B", 1.0),
    ("VIN", 13.5, 10.7, "B", 0.8), ("GND", 10.96, 10.7, "B", 0.8), ("EN", 8.42, 10.7, "B", 0.8),
    ("VOUT", 13.5, 3.9, "B", 0.8), ("GND", 10.96, 3.9, "B", 0.8), ("PG", 8.0, 3.9, "B", 0.8),
    ("5V", 3.6, 10.0, "F", 0.8),
    # pin labels are on the bottom only: on the top the header bodies cover the 1.1 mm left to the board edge
]
