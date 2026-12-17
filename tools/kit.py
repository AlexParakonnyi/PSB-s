"""Shared building blocks for module definitions (modules/<name>/module.py).

A part is a tuple:
    (ref, symbol lib_id, value, footprint, LCSC code, x, y, angle, {pin number: net}, extra)
x, y are in 1.27 mm grid steps.  Every pin needs a net; "NC" puts a no-connect flag; a net name ending
with "*" draws the stub without a label (the neighbouring part labels it).
"""

LIB = "pcb-modules"            # project-wide symbol / footprint library (lib/pcb-modules.*)

R0402 = "Resistor_SMD:R_0402_1005Metric"
R0603 = "Resistor_SMD:R_0603_1608Metric"
R0805 = "Resistor_SMD:R_0805_2012Metric"
R1206 = "Resistor_SMD:R_1206_3216Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
SOT23 = "Package_TO_SOT_SMD:SOT-23"
TP15 = "TestPoint:TestPoint_Pad_D1.5mm"
HDR2 = "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"
HDR3 = "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical"
SJ_OPEN = "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm"

NOBOM = {"bom": False}                       # not ordered from LCSC (pads, headers, jumpers)
TPX = {"bom": False, "hide_val": True}
SIDE = {"side": True}                        # reference / value to the right of a vertical two-pin part
IC = {"ref_at": (0, -12.0, None), "val_at": (0, -10.0, None)}
FET = {"ref_at": (6.0, -1.0, "left"), "val_at": (6.0, 1.0, "left")}


def r(ref, val, lcsc, x, y, n1, n2, fp=R0402, angle=0, extra=SIDE):
    return (ref, "Device:R", val, fp, lcsc, x, y, angle, {"1": n1, "2": n2}, extra)


def c(ref, val, lcsc, x, y, n1, n2, fp=C0402, angle=0, extra=SIDE):
    return (ref, "Device:C", val, fp, lcsc, x, y, angle, {"1": n1, "2": n2}, extra)


def flag(n, x, y, net):
    return (f"#FLG{n:02d}", "power:PWR_FLAG", "PWR_FLAG", "", "", x, y, 0, {"1": net}, NOBOM)
