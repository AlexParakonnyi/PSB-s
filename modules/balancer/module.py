"""balancer: stand-alone cell balancer for ready-made 2S, 3S and 4S Li-ion packs.

One HY2213-BB3A per cell: above 4.20 V it turns on an N-FET that bleeds ~70 mA through two 120 Ohm resistors and
lights a red LED.  Three balance sockets in parallel (JST XH 3, 4 and 5 pins) take the standard 2S, 3S and 4S
balance plugs; channels above the plugged-in cell count stay unpowered.
Values: HY2213 datasheet DS-HY2213-V05 (example circuit, section 9); docs/architecture.md, 6.
"""
from kit import FET, LIB, R0603, R1206, C0603, SOT23, c, r

NAME = "balancer"
TITLE = "balancer: балансировка сборок 2S–4S"
REV = "0.1"
DATE = "2026-12-22"
SOURCE = "Даташит HY2213 DS-HY2213-V05; architecture.md, разд. 6"
PAPER = "A3"

SOT236 = "Package_TO_SOT_SMD:SOT-23-6"
LED_FP = "LED_SMD:LED_0603_1608Metric"
LEDX = {"ref_at": (-2.6, -1.0, "left"), "val_at": (-2.6, 1.0, "left")}
IC6 = {"ref_at": (0, -10.0, None), "val_at": (0, 10.0, None)}
QX = {"ref_at": (6.0, -1.0, "left"), "val_at": (6.0, 1.0, "left")}
C100N = "C14663"               # 100 nF 50 V X7R 0603 (Basic)
XH = "Connector_JST:JST_XH_B{n}B-XH-A_1x0{n}_P2.50mm_Vertical"
XH_LCSC = {3: "C144394", 4: "C144395", 5: "C157991"}


def rr(ref, val, lcsc, x, y, n1, n2, fp=R0603):
    return r(ref, val, lcsc, x, y, n1, n2, fp=fp)


def channel(k, y):
    """Cell k (B{k-1}..B{k}): HY2213-BB3A, supply filter, N-FET, two bleed resistors, LED."""
    lo, hi = f"B{k - 1}", f"B{k}"
    vdd, bg, bl, ls = f"V{k}", f"BG{k}", f"BL{k}", f"LS{k}"
    x = 70
    return [
        rr(f"R{k}", "100", "C22775", x, y, hi, vdd),
        c(f"C{k}", "100nF", C100N, x + 12, y, vdd, lo, fp=C0603),
        (f"U{k}", f"{LIB}:HY2213", "HY2213-BB3A", SOT236, "C113632", x + 36, y, 0,
         {"1": "NC", "2": vdd, "3": lo, "4": "NC", "5": "NC", "6": bg}, IC6),
        (f"Q{k}", "Transistor_FET:AO3400A", "AO3400A", SOT23, "C20917", x + 62, y, 0,
         {"1": bg, "2": lo, "3": bl}, QX),
        rr(f"R{2 * k + 3}", "120 1206", "C17909", x + 82, y, hi, bl, fp=R1206),
        rr(f"R{2 * k + 4}", "120 1206", "C17909", x + 94, y, hi, bl, fp=R1206),
        rr(f"R{k + 12}", "1k", "C21190", x + 106, y, hi, ls),
        (f"D{k}", "Device:LED", "red", LED_FP, "C2286", x + 118, y, 90, {"1": bl, "2": ls}, LEDX),
    ]


def socket(ref, n, y):
    pins = {str(i + 1): f"B{i}" for i in range(n)}
    return (ref, f"Connector_Generic:Conn_01x0{n}", f"{n - 1}S", XH.format(n=n), XH_LCSC[n], 30, y, 0, pins, {})


PARTS = [
    socket("J1", 3, 50),
    socket("J2", 4, 80),
    socket("J3", 5, 115),
    *channel(1, 50),
    *channel(2, 80),
    *channel(3, 110),
    *channel(4, 140),
]

NOTES = [
    (14, 20, 2.0, "balancer: балансировка готовых сборок Li-ion 2S, 3S, 4S"),
    (14, 175, 1.27,
     "Разъёмы J1 (2S, XH-3), J2 (3S, XH-4), J3 (4S, XH-5) соединены параллельно: контакт 1 — минус ячейки 1 (B0), дальше по порядку до плюса верхней ячейки.\n"
     "Подключать один штекер балансировки — тот, что подходит к сборке. Каналы выше числа ячеек остаются без питания и не работают.\n"
     "Балансировка: при 4,20 В на ячейке (возврат 4,19 В) HY2213-BB3A открывает свой ключ, ток ≈ 4,2 В / 60 Ом ≈ 70 мА (0,15 Вт на каждый резистор 1206),\n"
     "светодиод канала горит, пока идёт сброс. Без сброса каждая HY2213 берёт от ячейки ≈ 2 мкА — плату можно оставлять подключённой.\n"
     "Плата работает при заряде сборки обычным зарядником (2S 8,4 В, 3S 12,6 В, 4S 16,8 В): ток 70 мА поддерживает равенство ячеек,\n"
     "разбежавшиеся ячейки выравнивает медленно (≈ 70 мА·ч за час). Защиты от перезаряда и переразряда нет — это делает BMS сборки.\n"
     "Ошибки штекера (перевёрнутый, сдвинутый) плата не переносит: к HY2213 и AO3400A попадёт напряжение нескольких ячеек обратной полярности."),
]
