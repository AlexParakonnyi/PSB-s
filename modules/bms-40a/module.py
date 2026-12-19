"""bms-40a: protection and balancing for 3S / 4S Li-ion packs, 40 A discharge.

BQ7791500 (TI): overvoltage, undervoltage, overcurrent, short circuit, temperature, open wire and passive
balancing in one chip.  Low-side back-to-back N-FETs (two in parallel per direction), 1 mOhm sense.
Values checked against TI SLUSCU0L (docs/architecture.md, 6).
"""
from kit import LIB, R0603, R0805, C0603, SOT23, TP15, TPX, NOBOM, SIDE, SJ_OPEN, c, r

NAME = "bms-40a"
TITLE = "bms-40a: защита и балансировка 3S / 4S, 40 А"
REV = "0.3"
DATE = "2026-12-19"
SOURCE = "Расчёты — docs/architecture.md, раздел 6; даташит TI SLUSCU0L (BQ77915)"
PAPER = "A3"

XH5 = "Connector_JST:JST_XH_B5B-XH-A_1x05_P2.50mm_Vertical"
XT90 = f"{LIB}:AMASS_XT90PW-M_1x02_P10.90mm_Horizontal"    # KiCad footprint + 3D model of LCSC C3040689
TSSOP24 = "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm"
PDFN = f"{LIB}:PDFN-8_5x6mm_P1.27mm_HUAYI"
R2512 = "Resistor_SMD:R_2512_6332Metric"
SOD123 = "Diode_SMD:D_SOD-123"
SJ3 = "Jumper:SolderJumper-3_P1.3mm_Open_RoundedPad1.0x1.5mm"
DX = {"ref_at": (-2.6, -1.0, "left"), "val_at": (-2.6, 1.0, "left")}
ICX = {"ref_at": (-6.0, -18.5, None), "val_at": (7.0, -18.5, None)}
QX = {"ref_at": (13.0, -2.0, None), "val_at": (18.0, 1.0, None)}
C1U = "C15849"                 # 1 uF 50 V X5R 0603
C1T = "C52923"                 # 1 uF 25 V X5R 0402 (Basic): each tap capacitor sees one cell
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C100N = "C14663"               # 100 nF 50 V X7R 0603 (Basic)


def rr(ref, val, lcsc, x, y, n1, n2, fp=R0603):
    return r(ref, val, lcsc, x, y, n1, n2, fp=fp)


def cc(ref, val, lcsc, x, y, n1, n2, fp=C0603):
    return c(ref, val, lcsc, x, y, n1, n2, fp=fp)


def nfet(ref, x, y, s, g, d):
    return (ref, f"{LIB}:HYG015N04LS1C2", "HYG015N04LS1C2", PDFN, "C2874970", x, y, 0,
            {"1": s, "2": s, "3": s, "4": g, "5": d, "6": d, "7": d, "8": d, "9": d}, QX)


PARTS = [
    # ---- cell taps: input filter, the same resistors set the balancing current -----------------------------
    ("J3", "Connector_Generic:Conn_01x05", "BALANCE", XH5, "C157991", 24, 46, 0,
     {"1": "B0", "2": "B1", "3": "B2", "4": "B3", "5": "B4"}, {}),
    rr("R1", "47", "C17714", 44, 46, "B0", "VC0", fp=R0805),
    rr("R2", "47", "C17714", 56, 46, "B1", "VC1", fp=R0805),
    rr("R3", "47", "C17714", 68, 46, "B2", "VC2", fp=R0805),
    rr("R4", "47", "C17714", 80, 46, "B3", "VC3", fp=R0805),
    rr("R5", "47", "C17714", 92, 46, "B4", "VC4", fp=R0805),
    cc("C1", "1uF 25V", C1T, 106, 46, "VC0", "BM", fp=C0402),
    cc("C2", "1uF 25V", C1T, 118, 46, "VC1", "BM", fp=C0402),
    cc("C3", "1uF 25V", C1T, 130, 46, "VC2", "VC1", fp=C0402),
    cc("C4", "1uF 25V", C1T, 142, 46, "VC3", "VC2", fp=C0402),
    cc("C5", "1uF 25V", C1T, 154, 46, "VC4", "VC3", fp=C0402),
    ("JP1", "Jumper:SolderJumper_2_Open", "3S", SJ_OPEN, "", 172, 46, 0, {"1": "VC3", "2": "VC4"}, NOBOM),
    ("JP2", "Jumper:SolderJumper_3_Open", "3S - CCFG - 4S", SJ3, "", 196, 46, 0,
     {"1": "BM", "2": "CCFG", "3": "AVDD"}, NOBOM),
    # ---- supply and configuration -------------------------------------------------------------------------
    rr("R6", "1k", "C21190", 24, 72, "BP", "VDD"),
    cc("C6", "1uF 50V", C1U, 36, 72, "VDD", "BM"),
    cc("C7", "1uF 50V", C1U, 48, 72, "AVDD", "BM"),
    rr("R7", "10k", "C25804", 60, 72, "B3", "PRES"),
    rr("R8", "10k", "C25804", 72, 72, "CBI", "BM"),
    rr("R9", "100k", "C25803", 84, 72, "OCDP", "BM"),
    rr("R10", "10k", "C25804", 96, 72, "VTB", "TS"),
    ("TH1", "Device:Thermistor_NTC", "10k B3435", R0603, "C13564", 108, 72, 0,
     {"1": "TS", "2": "BM"}, SIDE),
    # ---- battery connector, current sense -------------------------------------------------------------------
    ("J1", "Connector_Generic:Conn_01x02", "BATTERY", XT90, "C3040689", 24, 102, 0,
     {"1": "BM", "2": "BP"}, {}),                                  # KiCad footprint: pad 1 "-", pad 2 "+"
    rr("R11", "2m 3W", "C2994640", 44, 102, "BM", "SN", fp=R2512),
    rr("R12", "2m 3W", "C2994640", 58, 102, "BM", "SN", fp=R2512),
    rr("R13", "100", "C22775", 72, 102, "BM", "SRP"),
    rr("R14", "100", "C22775", 84, 102, "SN", "SRN"),
    cc("C8", "100nF", C100N, 96, 102, "SRP", "SRN"),
    cc("C9", "100nF", C100N, 108, 102, "SRP", "BM"),
    cc("C10", "100nF", C100N, 120, 102, "SRN", "BM"),
    # ---- protector ------------------------------------------------------------------------------------------
    ("U1", f"{LIB}:BQ77915PW", "BQ7791500PWR", TSSOP24, "C2876946", 160, 104, 0,
     {"1": "VDD", "2": "AVDD", "3": "VC4", "4": "VC4", "5": "VC3", "6": "VC2", "7": "VC1", "8": "VC0",
      "9": "BM", "10": "SRP", "11": "SRN", "12": "DSG", "13": "CHG", "14": "LD", "15": "NC", "16": "CBI",
      "17": "OCDP", "18": "TS", "19": "VTB", "20": "CCFG", "21": "NC", "22": "PRES", "23": "BM",
      "24": "BM"}, ICX),
    # ---- discharge FETs (source to the sense resistor) --------------------------------------------------------
    # turn-on: DSG -> R15 -> D3 -> gates; turn-off: Q5 pulls the gates to the sources through R25 (fast)
    rr("R15", "4.7k", "C23162", 196, 78, "DSG", "DB"),
    ("D3", "Device:D", "1N4148W", SOD123, "C2099", 208, 60, 90, {"1": "DG", "2": "DB"}, DX),
    ("Q5", "Transistor_BJT:MMBT3906", "MMBT3906", SOT23, "C2143", 224, 60, 0,
     {"1": "DB", "2": "DG", "3": "DC"}, {}),
    rr("R25", "470", "C23179", 240, 60, "DC", "SN"),
    rr("R16", "1M", "C22935", 208, 78, "DG", "SN"),
    rr("R17", "10", "C22859", 220, 78, "DG", "G1"),
    rr("R18", "10", "C22859", 232, 78, "DG", "G2"),
    nfet("Q1", 258, 78, "SN", "G1", "DD"),
    nfet("Q2", 288, 78, "SN", "G2", "DD"),
    # ---- charge FETs (source to PACK-) ------------------------------------------------------------------------
    rr("R19", "1k", "C21190", 196, 106, "CHG", "CH1"),
    rr("R20", "1M", "C22935", 208, 106, "CH1", "CG"),
    ("D1", "Device:D", "1N4148W", SOD123, "C2099", 222, 106, 90, {"1": "CG", "2": "CH1"}, DX),
    rr("R21", "3.3M", "C26096", 196, 132, "CG", "PM"),
    ("D2", "Device:D_Zener", "BZT52C16", SOD123, "C2105", 216, 132, 90, {"1": "CG", "2": "PM"}, DX),
    rr("R22", "10", "C22859", 230, 132, "CG", "G3"),
    rr("R23", "10", "C22859", 242, 132, "CG", "G4"),
    nfet("Q3", 258, 118, "PM", "G3", "DD"),
    nfet("Q4", 288, 118, "PM", "G4", "DD"),
    rr("R24", "470k", "C23178", 250, 144, "LD", "PM"),
    ("J2", "Connector_Generic:Conn_01x02", "PACK", XT90, "C3040689", 274, 146, 0,
     {"1": "PM", "2": "BP"}, {}),
    # clamps the wiring-inductance spike when the FETs open on a short circuit
    ("D4", "Device:D_Zener", "SMCJ18A", "Diode_SMD:D_SMC", "C151906", 298, 146, 90,
     {"1": "BP", "2": "PM"}, DX),
    # ---- test pads ------------------------------------------------------------------------------------------
    ("TP1", "Connector:TestPoint", "B+", TP15, "", 24, 134, 0, {"1": "BP"}, TPX),
    ("TP2", "Connector:TestPoint", "B-", TP15, "", 30, 134, 0, {"1": "BM"}, TPX),
    ("TP3", "Connector:TestPoint", "P-", TP15, "", 36, 134, 0, {"1": "PM"}, TPX),
    ("TP4", "Connector:TestPoint", "VDD", TP15, "", 42, 134, 0, {"1": "VDD"}, TPX),
    ("TP5", "Connector:TestPoint", "AVDD", TP15, "", 48, 134, 0, {"1": "AVDD"}, TPX),
    ("TP6", "Connector:TestPoint", "DSG", TP15, "", 54, 134, 0, {"1": "DG"}, TPX),
    ("TP7", "Connector:TestPoint", "CHG", TP15, "", 60, 134, 0, {"1": "CG"}, TPX),
]

NOTES = [
    (14, 14, 2.0, "bms-40a: защита и балансировка батареи 3S / 4S Li-ion, разряд до 40 А"),
    (14, 18, 1.27,
     "Силовая цепь: минус батареи (BM) → шунт R11 ‖ R12 = 1 мОм → Q1 ‖ Q2 (разряд) → Q3 ‖ Q4 (заряд) → минус нагрузки и зарядника (PM). Плюс проходит напрямую.\n"
     "Пороги BQ7791500: перезаряд 4,20 В на ячейку (возврат 4,00 В), переразряд 2,90 В (возврат 3,30 В и снятая нагрузка), задержка 1 с.\n"
     "Ток разряда: отключение при 60 А (48–72 А) через 0,18 с; короткое замыкание — 120 А (96–144 А) через 1 мс; ток заряда — до 60 А. Возврат — после снятия нагрузки.\n"
     "Зарядник настраивать на ≤ 4,15 В на ячейку: при 4,20 В защита по перезаряду будет прерывать заряд."),
    (14, 150, 1.27,
     "4S: JP1 разомкнута, JP2 — середина на сторону 4S (AVDD); разъём BALANCE: 1 — минус ячейки 1 (только измерение, с силовым минусом на плате не соединён), 2…5 — плюсы ячеек 1…4.\n"
     "3S: JP1 запаяна, JP2 — середина на сторону 3S (BM); контакт 5 разъёма BALANCE свободен. Перемычки ставить до подключения батареи.\n"
     "JP2 обязательна: без неё микросхема ждёт 5 ячеек и разряд не включится. Запаивать только одну сторону — мостик на все три площадки замыкает AVDD на минус.\n"
     "Балансировка внутренними ключами микросхемы через R1…R5: ≈ 40 мА (4,2 В / (2 × 47 Ом + 12 Ом)). Работает только при заряде током выше ≈ 1,9 А (типовой порог,\n"
     "допуск не задан) и при срабатывании защиты по перезаряду; начинается с 3,8 В на ячейке. При заряде 2 А может не включаться — нужен заряд от 3 А или внешний балансир (balancer).\n"
     "TH1 — датчик на плате (рядом с транзисторами), защищает плату, а не ячейки: разряд −10…+65 °C, заряд 0…+45 °C. Обрыв провода балансировки — отключение обоих ключей.\n"
     "Потери при 40 А ≈ 5 Вт (ключи ≈ 4 Вт, шунт 1,6 Вт): плата — медь 70 мкм с двух сторон и переходные рядом с ключами; длительно 40 А — только после замера нагрева.\n"
     "Разъёмы XT90PW (контакт 1 — минус, 2 — плюс): по даташиту Amass 30 А длительно и 60 А до 1 мин — длительный ток платы ограничен ими.\n"
     "Выключение разряда: Q5 разряжает затворы Q1, Q2 через R25 за ≈ 5 мкс (через один R15 было бы ≈ 50 мкс — ключи вне области безопасной работы при КЗ); включение — через R15 и D3.\n"
     "D4 гасит выброс индуктивности проводов при отключении КЗ. R20 + D1 и D2 защищают затворы Q3, Q4, когда нагрузка тянет PM вверх при закрытых ключах.\n"
     "Отключение короткого замыкания проверить на макете до работы с полной батареей."),
]
