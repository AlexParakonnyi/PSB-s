"""charger-dc: Li-ion charger for 2S / 3S / 4S packs from a 12-24 V DC supply, 2 A, with power path.

BQ24610 (TI): 600 kHz synchronous buck charge controller with external FETs.  The load is fed from SYS:
from the supply through Q1/Q2 while it is present, from the pack through Q3 when it is not.
Values checked against TI SLUS892D (docs/architecture.md, 6).
"""
from kit import LIB, C0402, R0603, R0805, R1206, C0603, C0805, C1206, TP15, TPX, NOBOM, SIDE, SJ_OPEN, c, flag, r

NAME = "charger-dc"
TITLE = "charger-dc: зарядка 2S–4S от блока 12–24 В, 2 А"
REV = "0.5"
DATE = "2026-12-19"
SOURCE = "Расчёты — docs/architecture.md, раздел 6; даташит TI SLUS892D (BQ24610)"
PAPER = "A3"

HDR5 = "Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical"
XH3 = "Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical"
TB2 = f"{LIB}:TerminalBlock_Kefa_KF301-5.0-2P_P5.00mm"
# TI RGE0024B: pad 2.45 mm; KiCad footprint with a 3D model that exists; heat vias are in board.py
QFN24 = f"{LIB}:VQFN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm"
SO8 = "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"
LED_FP = "LED_SMD:LED_0603_1608Metric"
LEDX = {"ref_at": (-2.6, -1.0, "left"), "val_at": (-2.6, 1.0, "left")}
ICX = {"ref_at": (-8.0, -27.0, None), "val_at": (9.0, -27.0, None)}
PF = {"ref_at": (-8.0, -6.5, None), "val_at": (-9.5, 6.5, None)}
NF = {"ref_at": (0, -8.0, None), "val_at": (0, 8.0, None)}
C100N = "C14663"               # 100 nF 50 V X7R 0603 (Basic)
C1U = "C15849"                 # 1 uF 50 V X5R 0603
C10U = "C13585"                # 10 uF 50 V X5R 1206
C10X7 = "C5449000"             # 10 uF 50 V X7R 1206 (battery side: holds capacitance under DC bias)
R100K = "C25803"


def rr(ref, val, lcsc, x, y, n1, n2, fp=R0603):
    return r(ref, val, lcsc, x, y, n1, n2, fp=fp)


def cc(ref, val, lcsc, x, y, n1, n2, fp=C0603):
    return c(ref, val, lcsc, x, y, n1, n2, fp=fp)


def pfet(ref, x, y, s, g, d, val="AO4485", lcsc="C51499"):
    return (ref, f"{LIB}:AO4485", val, SO8, lcsc, x, y, 0,
            {"1": s, "2": s, "3": s, "4": g, "5": d, "6": d, "7": d, "8": d}, PF)


PARTS = [
    # ---- supply input, reverse-blocking and input FETs, input current sense ---------------------------------
    ("J1", "Connector:Screw_Terminal_01x02", "DC IN 12-24V", TB2, "C474881", 24, 46, 0,
     {"1": "VRAW", "2": "GND"}, {}),
    ("F1", "Device:Fuse", "5A 0451005", f"{LIB}:Fuse_2410_6125Metric", "C48467", 32, 40, 0,
     {"1": "VRAW", "2": "VIN"}, SIDE),
    rr("R1", "2", "C17942", 45, 46, "VIN", "SNB", fp=R1206),
    cc("C1", "2.2uF 50V", "C125847", 52, 46, "SNB", "GND", fp=C0805),
    # Q1 blocks a reversed supply: sees VIN + battery, so 60 V (AO4421, same pinout as AO4485)
    pfet("Q1", 72, 46, "CS", "ACG", "VIN", val="AO4421 60V", lcsc="C33484"),
    pfet("Q2", 96, 46, "CS", "ACG", "ACP"),
    rr("R2", "10m 1W", "C601097", 116, 46, "ACP", "SYS", fp=R1206),
    cc("C2", "100nF", C100N, 130, 46, "ACP", "SYS"),                  # filter on the pair, half way to U1
    cc("C3", "100nF", C100N, 142, 46, "ACP", "GND"),
    cc("C4", "10uF 50V", C10U, 154, 46, "SYS", "GND", fp=C1206),
    cc("C5", "10uF 50V", C10U, 168, 46, "SYS", "GND", fp=C1206),
    rr("R3", "10", "C17415", 182, 46, "CS", "VCC", fp=R0805),
    cc("C6", "1uF 50V", C1U, 194, 46, "VCC", "GND"),
    rr("R4", "100k", R100K, 208, 46, "CS", "ACG"),
    cc("C7", "100nF", C100N, 220, 46, "CS", "ACG"),
    rr("R5", "1k", "C21190", 232, 46, "ACDRV", "ACG"),
    # ---- controller ---------------------------------------------------------------------------------------
    ("U1", "Battery_Management:BQ24610", "BQ24610RGER", QFN24, "C19384", 150, 104, 0,
     {"1": "SYS", "2": "ACP", "3": "ACDRV", "4": "CE", "5": "STAT1", "6": "TS", "7": "TTC", "8": "PG",
      "9": "STAT2", "10": "VREF", "11": "ISET1", "12": "VFB", "13": "BAT", "14": "SRP", "15": "ISET2",
      "16": "ACSET", "17": "GND", "18": "REGN", "19": "LODRV", "20": "PH", "21": "HIDRV", "22": "BTST",
      "23": "BATDRV", "24": "VCC", "25": "GND"}, ICX),
    # ---- current programming (dividers from VREF 3.3 V) ---------------------------------------------------
    rr("R6", "100k", R100K, 24, 78, "VREF", "ISET1"),
    rr("R7", "13.7k", "C22793", 36, 78, "ISET1", "GND"),
    rr("R8", "100k", R100K, 50, 78, "VREF", "ISET2"),
    rr("R9", "6.49k", "C140077", 62, 78, "ISET2", "GND"),
    rr("R10", "100k", R100K, 76, 78, "VREF", "ACSET"),
    rr("R11", "22.1k", "C25961", 88, 78, "ACSET", "GND"),
    c("C8", "1uF 25V", "C52923", 102, 78, "VREF", "GND"),          # 0402 right under pin 10 (VREF 3.3 V)
    rr("R12", "10k", "C25804", 114, 78, "VREF", "CE"),
    # ---- temperature window, safety timer -----------------------------------------------------------------
    rr("R13", "9.31k", "C23126", 24, 100, "VREF", "TSN"),
    rr("R14", "430k", "C25969", 36, 100, "TSN", "GND"),
    # TH1 is not fitted: on the board it measures the board, not the pack (external NTC on J2.2)
    ("TH1", "Device:Thermistor_NTC", "DNP 10k B3435", R0603, "", 48, 100, 0,
     {"1": "TSN", "2": "GND"}, {"side": True, "bom": False}),
    rr("R15", "100", "C22775", 64, 100, "TSN", "TS"),
    cc("C9", "100nF", C100N, 76, 100, "TS", "GND"),
    cc("C10", "56nF", "C1629", 90, 100, "TTC", "GND"),
    # ---- battery voltage: 2S by default, JP1 -> 3S, JP1 + JP2 -> 4S -----------------------------------------
    rr("R16", "294k 0.1%", "C861286", 24, 122, "BAT", "VFB"),
    cc("C11", "22pF", "C1653", 36, 122, "BAT", "VFB"),
    rr("R17", "100k 0.1%", "C122538", 48, 122, "VFB", "GND"),
    rr("R18", "150k 0.1%", "C326734", 60, 122, "VFB", "FB3"),
    ("JP1", "Jumper:SolderJumper_2_Open", "3S", SJ_OPEN, "", 76, 122, 0, {"1": "FB3", "2": "GND"}, NOBOM),
    rr("R19", "150k 0.1%", "C326734", 94, 122, "VFB", "FB4"),
    ("JP2", "Jumper:SolderJumper_2_Open", "4S", SJ_OPEN, "", 110, 122, 0, {"1": "FB4", "2": "GND"}, NOBOM),
    # ---- buck stage -----------------------------------------------------------------------------------------
    ("Q4", f"{LIB}:AO4884", "AO4884", SO8, "C485694", 192, 78, 0,
     {"1": "PH", "2": "HIDRV", "3": "GND", "4": "LODRV", "5": "PH", "6": "PH", "7": "SYS", "8": "SYS"}, NF),
    ("D1", "Device:D_Schottky", "B5819WS", "Diode_SMD:D_SOD-323", "C64886", 214, 78, 90,
     {"1": "BTST", "2": "REGN"}, LEDX),
    cc("C12", "100nF", C100N, 226, 78, "BTST", "PH"),
    cc("C13", "1uF 50V", C1U, 238, 78, "REGN", "GND"),
    ("L1", "Device:L", "6.8uH 3A", "Inductor_SMD:L_Sunlord_SWPA6045S", "C57254", 250, 78, 0,
     {"1": "PH", "2": "SRP"}, SIDE),
    rr("R20", "10m 1W", "C601097", 264, 78, "SRP", "BAT", fp=R1206),
    c("C14", "100nF 50V", "C307331", 278, 78, "SRP", "BAT"),          # filter at U1 pins 13-14
    cc("C15", "100nF", C100N, 290, 78, "SRP", "GND"),
    # 3 x 10 uF X7R: output L-C resonance must stay within 12-17 kHz (TI SLUS892D, 10.2.1.2.3)
    cc("C16", "10uF 50V X7R", C10X7, 302, 78, "BAT", "GND", fp=C1206),
    cc("C17", "10uF 50V X7R", C10X7, 190, 104, "BAT", "GND", fp=C1206),
    cc("C18", "10uF 50V X7R", C10X7, 200, 146, "BAT", "GND", fp=C1206),
    # C19 not fitted: with 3 x 10 uF the L-C resonance stays in 12-17 kHz for 2S as well as 4S
    ("C19", "Device:C", "DNP 10uF 50V", C1206, "", 218, 146, 0, {"1": "BAT", "2": "GND"}, {"side": True, "bom": False}),
    cc("C21", "100nF", C100N, 302, 104, "SYS", "GND"),                 # at the Q4 drain: high-frequency loop
    # ---- battery FET ----------------------------------------------------------------------------------------
    pfet("Q3", 212, 104, "SYS", "BG", "BAT"),
    # ---- input surge: electrolytic damps the hot-plug ringing, TVS clamps what is left --------------------
    ("C20", "Device:C_Polarized", "47uF 50V", "Capacitor_SMD:CP_Elec_6.3x7.7", "C2887275", 236, 146, 0,
     {"1": "VIN", "2": "GND"}, SIDE),
    ("D5", "Device:D_Zener", "SMBJ26A", "Diode_SMD:D_SMB", "C123820", 260, 146, 90,
     {"1": "VIN", "2": "GND"}, LEDX),
    rr("R21", "100k", R100K, 228, 104, "SYS", "BG"),
    rr("R22", "1k", "C21190", 240, 104, "BATDRV", "BG"),
    # ---- status -------------------------------------------------------------------------------------------
    rr("R23", "2.2k", "C4190", 256, 100, "REGN", "LA1"),
    ("D2", "Device:LED", "red CHG", LED_FP, "C2286", 256, 114, 90, {"1": "STAT1", "2": "LA1"}, LEDX),
    rr("R24", "2.2k", "C4190", 272, 100, "REGN", "LA2"),
    ("D3", "Device:LED", "green DONE", LED_FP, "C12624", 272, 114, 90, {"1": "STAT2", "2": "LA2"}, LEDX),
    rr("R25", "2.2k", "C4190", 290, 100, "REGN", "LA3"),
    ("D4", "Device:LED", "green PWR", LED_FP, "C12624", 290, 114, 90, {"1": "PG", "2": "LA3"}, LEDX),
    # ---- connectors, test pads ------------------------------------------------------------------------------
    ("J2", "Connector_Generic:Conn_01x03", "BATTERY", XH3, "C144394", 24, 146, 0,
     {"1": "BATP", "2": "TSN", "3": "GND"}, {}),
    ("F2", "Device:Fuse", "5A 0451005", f"{LIB}:Fuse_2410_6125Metric", "C48467", 42, 136, 0,
     {"1": "BATP", "2": "BAT"}, SIDE),
    ("J3", "Connector:Screw_Terminal_01x02", "OUT (SYS)", TB2, "C474881", 48, 146, 0,
     {"1": "SYS", "2": "GND"}, {}),
    ("J4", "Connector_Generic:Conn_01x05", "CTRL", HDR5, "", 72, 146, 0,
     {"1": "STAT2", "2": "PG", "3": "STAT1", "4": "CE", "5": "GND"}, NOBOM),
    ("TP1", "Connector:TestPoint", "VIN", TP15, "", 96, 148, 0, {"1": "VIN"}, TPX),
    ("TP2", "Connector:TestPoint", "SYS", TP15, "", 102, 148, 0, {"1": "SYS"}, TPX),
    ("TP3", "Connector:TestPoint", "BAT", TP15, "", 108, 148, 0, {"1": "BAT"}, TPX),
    ("TP4", "Connector:TestPoint", "VREF", TP15, "", 114, 148, 0, {"1": "VREF"}, TPX),
    ("TP5", "Connector:TestPoint", "REGN", TP15, "", 120, 148, 0, {"1": "REGN"}, TPX),
    ("TP6", "Connector:TestPoint", "PH", TP15, "", 126, 148, 0, {"1": "PH"}, TPX),
    ("TP7", "Connector:TestPoint", "GND", TP15, "", 132, 148, 0, {"1": "GND"}, TPX),
    ("TP8", "Connector:TestPoint", "GND", TP15, "", 138, 148, 0, {"1": "GND"}, TPX),
    flag(1, 156, 150, "VCC"),
    flag(2, 164, 150, "GND"),
    flag(3, 172, 150, "PH"),
    flag(4, 180, 150, "BTST"),
]

NOTES = [
    (14, 14, 2.0, "charger-dc: зарядка батареи 2S / 3S / 4S Li-ion от блока 12–24 В, 2 А, нагрузка работает во время зарядки"),
    (14, 18, 1.27,
     "F1 5 А — вход блока, F2 5 А — плюс батареи. Переполюсовка блока: ток идёт через D5, F1 сгорает (заменить F1). Разъём батареи XH — до 2,5 А длительно.\n"
     "Нагрузку подключать к OUT (SYS), до 3 А: есть блок — питание от блока через Q1/Q2, нет блока — от батареи через Q3. Переключает сама микросхема.\n"
     "Нагрузку больше 3 А брать прямо с платы защиты батареи; но нагрузка параллельно батарее выше 0,2 А не даёт заряду закончиться (через ≈ 5 ч — ошибка по времени).\n"
     "Блок должен быть выше полной батареи минимум на 2 В: 12 В — только 2S (8,3 В); 3S (12,4 В) — от 15 В; 4S (16,5 В) — от 19 В. Предел входа 26 В (TVS D5).\n"
     "Ток заряда: I = U(ISET1) / 0,2 В × 1 А. R7: 13,7 кОм — 2,0 А; 10 кОм — 1,5 А; 6,49 кОм — 1,0 А. Не больше 0,5 C ячейки. Выше 2,5 А — другой дроссель (насыщение 4,3 А).\n"
     "Предзаряд и окончание заряда: R9 6,49 кОм — 0,2 А. Предел тока блока (заряд + нагрузка): R11 22,1 кОм — 3,0 А; при превышении ток заряда снижается сам.\n"
     "R11 ставить под свой блок: 13 кОм — 1,9 А (блок 2 А); 22,1 кОм — 3,0 А (блок от 3 А). Ёмкость нагрузки на OUT — не больше ≈ 100 мкФ (бросок тока через Q1/Q2)."),
    (14, 160, 1.27,
     "Число ячеек: JP1 и JP2 разомкнуты — 2S, 8,27 В; запаяна JP1 — 3S, 12,39 В; запаяны JP1 и JP2 — 4S, 16,51 В (4,13 В на ячейку). Запаивать до подключения батареи.\n"
     "ВНИМАНИЕ: перемычки 3S / 4S при батарее с меньшим числом ячеек — перезаряд. Число ячеек подписать на плате; батарею подключать только через плату защиты. Одна JP2 без JP1 даёт 3S.\n"
     "Делитель R16…R19 — резисторы 0,1 %: с 1 % напряжение доходило бы до 4,22 В на ячейку, выше порога bms-40a.\n"
     "Заряд до 4,13 В на ячейку (R16 294 кОм) — под порог перезаряда 4,20 В платы защиты bms-40a; для 4,20 В на ячейку R16 = 300 кОм.\n"
     "Балансировки и защиты ячеек на плате нет — батарея подключается через плату защиты (bms-40a). Зарядник даёт общий ток и общее напряжение.\n"
     "Датчик температуры обязателен и стоит у ячеек: 10 кОм B3435 между средним контактом разъёма батареи и землёй; заряд при ≈ 0…45 °C. Без датчика заряда нет.\n"
     "TH1 на плате не ставится: плата нагревается на 15–50 °C и останавливала бы заряд. Для проверки на столе — резистор 10 кОм вместо датчика.\n"
     "C19 не ставится: с тремя 10 мкФ резонанс выхода 12–17 кГц и для 2S, и для 4S. Ток входа R11 2,99 А общий: при нагрузке 3 А заряда почти нет.\n"
     "CE: R12 держит заряд разрешённым; 0 на выводе CE разъёма CTRL запрещает заряд (обесточенный контроллер на CTRL тоже прижимает CE). C10 56 нФ — предельное время заряда ≈ 5 ч.\n"
     "STAT1, STAT2, PG на разъёме CTRL — открытый сток: низкий уровень — активно; подтяжку к 3,3 В ставит контроллер. Светодиоды питаются от REGN (6 В) и при CE = 0 погашены все.\n"
     "D2 (красный) — идёт заряд; D3 (зелёный) — заряд окончен; оба погашены — ошибка, перегрев или нет батареи; D4 — блок питания в норме.\n"
     "R1 + C1, C20 и D5 гасят выброс при подключении блока «на горячую». Q1 (60 В) не даёт батарее питать вход: на нём напряжение блока плюс батареи.\n"
     "Q4 при 24 В греется сильнее всего (≈ 0,7–1,2 Вт): на первом образце измерить его температуру и выброс на PH. Порог защиты по току (≥ 5 А) выше насыщения L1 (4,3 А)."),
]
