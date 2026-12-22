"""bms-2s-40a: protection and balancing for 2S Li-ion packs, 40 A discharge.

HY2120-CB (HYCON): overvoltage, undervoltage, overcurrent and short circuit for two cells.  It senses the current
as the voltage from the cell minus to PACK- (CS pin): 1 mOhm shunt + the FET pair drop.
HY2213-BB3A per cell: above 4.20 V it turns on an N-FET that bleeds ~70 mA through two 120 Ohm resistors.
Power part (XT90 plugs, back-to-back N-FETs two in parallel per direction, shunt, fast turn-off of the discharge
gates) is the same as in bms-40a.  Values: HY2120 datasheet DS-HY2120-V15, HY2213 datasheet DS-HY2213-V05
(example circuit, section 9); docs/architecture.md, 6.
"""
from kit import FET, LIB, R0603, R1206, C0603, SOT23, TP15, TPX, c, r

NAME = "bms-2s-40a"
TITLE = "bms-2s-40a: защита и балансировка 2S, 40 А"
REV = "0.1"
DATE = "2026-12-22"
SOURCE = "Даташиты HY2120 DS-HY2120-V15, HY2213 DS-HY2213-V05; architecture.md, разд. 6"
PAPER = "A3"

XH3 = "Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical"
XT90 = f"{LIB}:AMASS_XT90PW-M_1x02_P10.90mm_Horizontal"    # KiCad footprint + 3D model of LCSC C3040689
PDFN = f"{LIB}:PDFN-8_5x6mm_P1.27mm_HUAYI"
SOT236 = "Package_TO_SOT_SMD:SOT-23-6"
R2512 = "Resistor_SMD:R_2512_6332Metric"
SOD123 = "Diode_SMD:D_SOD-123"
DX = {"ref_at": (-2.6, -1.0, "left"), "val_at": (-2.6, 1.0, "left")}
IC6 = {"ref_at": (0, -10.0, None), "val_at": (0, 10.0, None)}
QX = {"ref_at": (13.0, -2.0, None), "val_at": (18.0, 1.0, None)}
C100N = "C14663"               # 100 nF 50 V X7R 0603 (Basic)


def rr(ref, val, lcsc, x, y, n1, n2, fp=R0603):
    return r(ref, val, lcsc, x, y, n1, n2, fp=fp)


def cc(ref, val, lcsc, x, y, n1, n2, fp=C0603):
    return c(ref, val, lcsc, x, y, n1, n2, fp=fp)


def nfet(ref, x, y, s, g, d):
    return (ref, f"{LIB}:HYG015N04LS1C2", "HYG015N04LS1C2", PDFN, "C2874970", x, y, 0,
            {"1": s, "2": s, "3": s, "4": g, "5": d, "6": d, "7": d, "8": d, "9": d}, QX)


def balancer(n, x, lo, hi):
    """HY2213-BB3A across one cell (lo..hi): supply filter, N-FET, two bleed resistors."""
    u, q, rv, cv, rb1, rb2 = n
    vdd, bl = f"V{u}", f"BL{u}"
    return [
        rr(f"R{rv}", "100", "C22775", x, 40, hi, vdd),
        cc(f"C{cv}", "100nF", C100N, x + 12, 40, vdd, lo),
        (f"U{u}", f"{LIB}:HY2213", "HY2213-BB3A", SOT236, "C113632", x + 36, 40, 0,
         {"1": "NC", "2": vdd, "3": lo, "4": "NC", "5": "NC", "6": f"BG{u}"}, IC6),
        (f"Q{q}", "Transistor_FET:AO3400A", "AO3400A", SOT23, "C20917", x + 62, 40, 0,
         {"1": f"BG{u}", "2": lo, "3": bl}, FET),
        rr(f"R{rb1}", "120 1206", "C17909", x + 76, 40, hi, bl, fp=R1206),
        rr(f"R{rb2}", "120 1206", "C17909", x + 88, 40, hi, bl, fp=R1206),
    ]


PARTS = [
    # ---- balance connector and the two cell balancers ---------------------------------------------------------
    ("J3", "Connector_Generic:Conn_01x03", "BALANCE", XH3, "C144394", 24, 40, 0,
     {"1": "B0", "2": "B1", "3": "B2"}, {}),
    *balancer((2, 6, 3, 3, 5, 6), 40, "B0", "B1"),
    *balancer((3, 7, 4, 4, 7, 8), 140, "B1", "B2"),
    # ---- protector: supply from the balance lead, reference = power minus (Kelvin at the shunt) ---------------
    rr("R1", "330", "C23138", 24, 72, "B2", "VDD"),
    cc("C1", "100nF", C100N, 36, 72, "VDD", "BM"),
    rr("R2", "330", "C23138", 48, 72, "B1", "VC"),
    cc("C2", "100nF", C100N, 60, 72, "VC", "BM"),
    ("U1", f"{LIB}:HY2120", "HY2120-CB", SOT236, "C116509", 100, 104, 0,
     {"1": "DSG", "2": "CHG", "3": "CS", "4": "VC", "5": "VDD", "6": "BM"}, IC6),
    rr("R24", "2k", "C22975", 130, 104, "CS", "PM"),
    # ---- battery connector, current sense ----------------------------------------------------------------------
    ("J1", "Connector_Generic:Conn_01x02", "BATTERY", XT90, "C3040689", 24, 102, 0,
     {"1": "BM", "2": "BP"}, {}),                                  # KiCad footprint: pad 1 "-", pad 2 "+"
    rr("R11", "2m 3W", "C2994640", 44, 102, "BM", "SN", fp=R2512),
    rr("R12", "2m 3W", "C2994640", 58, 102, "BM", "SN", fp=R2512),
    # ---- discharge FETs (source to the shunt) ------------------------------------------------------------------
    # turn-on: DSG -> R15 -> D3 -> gates; turn-off: Q5 pulls the gates to the sources through R25 (fast)
    rr("R15", "4.7k", "C23162", 196, 78, "DSG", "DB"),
    ("D3", "Device:D", "1N4148W", SOD123, "C2099", 208, 60, 90, {"1": "DG", "2": "DB"}, DX),
    ("Q5", "Transistor_BJT:MMBT3906", "MMBT3906", SOT23, "C2143", 224, 60, 0,
     {"1": "DB", "2": "DG", "3": "DC"}, FET),
    rr("R25", "470", "C23179", 240, 60, "DC", "SN"),
    rr("R16", "1M", "C22935", 208, 78, "DG", "SN"),
    rr("R17", "10", "C22859", 220, 78, "DG", "G1"),
    rr("R18", "10", "C22859", 232, 78, "DG", "G2"),
    nfet("Q1", 258, 78, "SN", "G1", "DD"),
    nfet("Q2", 288, 78, "SN", "G2", "DD"),
    # ---- charge FETs (source to PACK-) -------------------------------------------------------------------------
    rr("R19", "1k", "C21190", 196, 106, "CHG", "CG"),
    rr("R21", "1M", "C22935", 196, 132, "CG", "PM"),
    ("D2", "Device:D_Zener", "BZT52C16", SOD123, "C2105", 216, 132, 90, {"1": "CG", "2": "PM"}, DX),
    rr("R22", "10", "C22859", 230, 132, "CG", "G3"),
    rr("R23", "10", "C22859", 242, 132, "CG", "G4"),
    nfet("Q3", 258, 118, "PM", "G3", "DD"),
    nfet("Q4", 288, 118, "PM", "G4", "DD"),
    ("J2", "Connector_Generic:Conn_01x02", "PACK", XT90, "C3040689", 274, 146, 0,
     {"1": "PM", "2": "BP"}, {}),
    # clamps the wiring-inductance spike when the FETs open on a short circuit
    ("D4", "Device:D_Zener", "SMCJ12A", "Diode_SMD:D_SMC", "C310006", 298, 146, 90,
     {"1": "BP", "2": "PM"}, DX),
    # ---- test pads ---------------------------------------------------------------------------------------------
    ("TP1", "Connector:TestPoint", "B+", TP15, "", 24, 134, 0, {"1": "BP"}, TPX),
    ("TP2", "Connector:TestPoint", "B-", TP15, "", 30, 134, 0, {"1": "BM"}, TPX),
    ("TP3", "Connector:TestPoint", "P-", TP15, "", 36, 134, 0, {"1": "PM"}, TPX),
    ("TP4", "Connector:TestPoint", "VDD", TP15, "", 42, 134, 0, {"1": "VDD"}, TPX),
    ("TP5", "Connector:TestPoint", "B1", TP15, "", 48, 134, 0, {"1": "B1"}, TPX),
    ("TP6", "Connector:TestPoint", "DSG", TP15, "", 54, 134, 0, {"1": "DG"}, TPX),
    ("TP7", "Connector:TestPoint", "CHG", TP15, "", 60, 134, 0, {"1": "CG"}, TPX),
]

NOTES = [
    (14, 14, 2.0, "bms-2s-40a: защита и балансировка батареи 2S Li-ion, разряд до 40 А"),
    (14, 18, 1.27,
     "Силовая цепь: минус батареи (BM) → шунт R11 ‖ R12 = 1 мОм → Q1 ‖ Q2 (разряд) → Q3 ‖ Q4 (заряд) → минус нагрузки и зарядника (PM). Плюс проходит напрямую.\n"
     "Пороги HY2120-CB: перезаряд 4,28 В на ячейку (возврат 4,08 В) через 1 с, переразряд 2,90 В (возврат 3,00 В) через 0,11 с; балансировка HY2213-BB3A — с 4,20 В."),
    (14, 150, 1.27,
     "Ток: HY2120 мерит напряжение от BM до PM (шунт + две пары ключей ≈ 3,0 мОм холодные, ≈ 3,8 мОм горячие). Разряд: 200 ± 30 мВ через 10 мс — отключение ≈ 45–77 А;\n"
     "КЗ: 1,0 В (0,6–1,4 В) через 0,25 мс — от ≈ 160 А. Заряд: −210 ± 30 мВ через 7 мс — ≈ 47–80 А. Возврат после КЗ и перегрузки — когда нагрузку сняли (> 450 кОм) или подключили зарядник.\n"
     "Разъём BALANCE: 1 — минус ячейки 1, 2 — средняя точка, 3 — плюс ячейки 2. Контакт 1 с силовым минусом на плате не соединён: по нему идёт только ток балансировки нижней ячейки.\n"
     "Без разъёма BALANCE у HY2120 нет питания — разряд и заряд выключены.\n"
     "Балансировка: при 4,20 В на ячейке (возврат 4,19 В) HY2213 открывает Q6 / Q7, ток ≈ 4,2 В / 60 Ом ≈ 70 мА (0,15 Вт на каждый резистор 1206). Зарядник — на 8,4 В;\n"
     "балансировка поддерживает равенство ячеек, разбежавшиеся ячейки выравнивает медленно.\n"
     "Потери при 40 А ≈ 5–6 Вт (ключи 3–4,5 Вт, шунт 1,6 Вт): плата — медь 70 мкм с двух сторон и переходные у ключей; длительно 40 А — только после замера нагрева.\n"
     "Разъёмы XT90PW (контакт 1 — минус, 2 — плюс): по даташиту Amass 30 А длительно и 60 А до 1 мин. Датчика температуры нет.\n"
     "Выключение разряда: Q5 разряжает затворы Q1, Q2 через R25 за единицы микросекунд; включение — через R15 и D3. D4 гасит выброс индуктивности проводов при отключении КЗ.\n"
     "R21 и D2 держат затворы Q3, Q4, когда зарядник тянет PM ниже BM. Отключение короткого замыкания проверить на макете до работы с полной батареей."),
]
