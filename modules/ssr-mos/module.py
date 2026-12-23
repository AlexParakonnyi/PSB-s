"""ssr-mos: solid-state relay on two back-to-back N-MOSFETs, 110-120 V AC or DC, on/off only.

IN (3.3 V, active high) -> AO3400A -> LEDs of two TLP3906 photovoltaic couplers.  Their outputs in series give
the gates 13-15 V (zener clamp) with no isolated supply.  Q1 and Q2 (IPA60R120P7, 650 V, isolated TO-220FP) sit
source to source, so the switch blocks both polarities: AC loads (LED lamps, no minimum current) and DC loads.
The TLP3906 delivers only microamps, so the FETs switch in milliseconds: no PWM.
Fuse, varistor and terminals as in ssr-ac-16a.  Mains rules: docs/architecture.md section 4.
TLP3906: datasheet rev. 3.0 (2019-12-22); IPA60R120P7: LCSC C536347.
"""
from kit import LIB, R0603, TP15, TPX, NOBOM, SIDE, FET, flag, r

NAME = "ssr-mos"
TITLE = "ssr-mos: реле на встречных MOSFET, 110–120 В"
REV = "0.1"
DATE = "2026-12-22"
SOURCE = "Даташит TLP3906 ред. 3.0; architecture.md, разделы 3.4 и 4"
PAPER = "A3"

HDR3 = "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical"
TB2 = f"{LIB}:TerminalBlock_Kefa_KF128-7.5-2P_P7.50mm"
TB_LCSC = "C474954"                                    # KF128-7.5-2P, 450 V 24 A
OPTO_FP = f"{LIB}:Toshiba_SO6-4_11-4M1S_P2.54mm"       # 5.1 mm between the pad rows
TO220F = "Package_TO_SOT_THT:TO-220F-3_Vertical"
SOD123 = "Diode_SMD:D_SOD-123"
LED_FP = "LED_SMD:LED_0603_1608Metric"
IC = {"ref_at": (0, -8.0, None), "val_at": (0, 8.0, None)}
DX = {"ref_at": (-2.6, -1.0, "left"), "val_at": (-2.6, 1.0, "left")}
Y = 60


def rr(ref, val, lcsc, x, y, n1, n2):
    return r(ref, val, lcsc, x, y, n1, n2, fp=R0603)


def mosfet(ref, x, y, d):
    return (ref, f"{LIB}:IPA60R120P7", "IPA60R120P7", TO220F, "C536347", x, y, 0,
            {"1": "GATE", "2": d, "3": "S"}, FET)


PARTS = [
    # ---- low-voltage side -------------------------------------------------------------------------------
    ("J1", "Connector_Generic:Conn_01x03", "CTRL", HDR3, "", 20, Y + 4, 0,
     {"1": "VCC", "2": "IN", "3": "GND"}, NOBOM),
    ("TP1", "Connector:TestPoint", "VCC", TP15, "", 20, Y + 24, 0, {"1": "VCC"}, TPX),
    ("TP2", "Connector:TestPoint", "IN", TP15, "", 26, Y + 24, 0, {"1": "IN"}, TPX),
    ("TP3", "Connector:TestPoint", "GND", TP15, "", 32, Y + 24, 0, {"1": "GND"}, TPX),
    flag(1, 20, Y + 36, "VCC"),
    flag(2, 28, Y + 36, "GND"),
    rr("R1", "100", "C22775", 48, Y, "IN", "GI"),
    rr("R2", "10k", "C25804", 58, Y, "GI", "GND"),
    ("Q3", "Transistor_FET:AO3400A", "AO3400A", "Package_TO_SOT_SMD:SOT-23", "C20917",
     52, Y + 20, 0, {"1": "GI", "2": "GND", "3": "K"}, FET),
    rr("R3", "150", "C22808", 76, Y, "VCC", "A1"),
    rr("R4", "150", "C22808", 86, Y, "VCC", "A2"),
    rr("R5", "1k", "C21190", 96, Y, "VCC", "LA"),
    ("D1", "Device:LED", "red", LED_FP, "C2286", 96, Y + 16, 90, {"1": "K", "2": "LA"}, DX),
    # ---- isolation barrier: two photovoltaic couplers, outputs in series ---------------------------------
    ("U1", f"{LIB}:TLP3906", "TLP3906", OPTO_FP, "C146278", 124, Y - 6, 0,
     {"1": "A1", "3": "K", "4": "MID", "6": "GATE"}, IC),
    ("U2", f"{LIB}:TLP3906", "TLP3906", OPTO_FP, "C146278", 124, Y + 22, 0,
     {"1": "A2", "3": "K", "4": "S", "6": "MID"}, IC),
    # ---- mains side: gates, back-to-back FETs ------------------------------------------------------------
    ("D2", "Device:D_Zener", "BZT52C15", SOD123, "C2104", 150, Y + 8, 90, {"1": "GATE", "2": "S"}, DX),
    rr("R6", "10M", "C7250", 160, Y + 8, "GATE", "S"),
    mosfet("Q1", 180, Y - 4, "L_F"),
    mosfet("Q2", 180, Y + 22, "LOAD"),
    ("J3", "Connector:Screw_Terminal_01x02", "LOAD", TB2, TB_LCSC, 214, Y + 20, 0,
     {"1": "LOAD", "2": "N"}, {}),
    # ---- mains input: fuse first, varistor after the fuse -------------------------------------------------
    ("J2", "Connector:Screw_Terminal_01x02", "AC IN", TB2, TB_LCSC, 150, 110, 0,
     {"1": "N", "2": "L"}, {}),
    ("F1", "Device:Fuse", "F5A 250V 5x20", f"{LIB}:Fuseholder_5x20mm_XFCN_BLX-A_P22.30mm", "C41371862", 170, 110, 90,
     {"1": "L", "2": "L_F"}, {}),
    ("RV1", "Device:Varistor", "10D241K", "Varistor:RV_Disc_D12mm_W4.6mm_P7.5mm", "C55213392", 186, 110, 0,
     {"1": "L_F", "2": "N"}, SIDE),
]

NOTES = [
    (14, 14, 2.0, "ssr-mos: реле на двух встречных MOSFET — сеть 110–120 В или постоянный ток, только включить / выключить"),
    (14, 18, 1.27,
     "Вход IN: логика 3,3 В, высокий — включено; 10 кОм к земле: при перезагрузке контроллера выключено. VCC = 3,3 В (при 5 В R3, R4 — 270 Ом).\n"
     "Ток светодиода каждой TLP3906: (3,3 − 1,65) / 150 ≈ 11 мА (рекомендовано 12, не больше 15 мА; порог ≤ 3 мА). Всего от VCC ≈ 24 мА.\n"
     "TLP3906: без нагрузки ≥ 7 В (обычно 9 В), ток ≥ 12 мкА. Выходы U1 и U2 последовательно — до ≈ 18 В; D2 держит затворы на 13–15 В (предел Q1, Q2 — 20 В).\n"
     "R6 10 МОм не даёт затворам набрать заряд от помех, пока оптопары выключены (берёт ≈ 1,5 мкА из 12)."),
    (140, 27, 1.6, "СЕТЬ 110–120 В — ОПАСНОЕ НАПРЯЖЕНИЕ"),
    (140, 30, 1.27,
     "Всё правее оптопар — сетевая зона; S, GATE, MID — под напряжением сети.\n"
     "Зазор до низковольтной части — между рядами площадок TLP3906, 5,1 мм (корпус SO6: путь утечки и зазор ≥ 5,0 мм, изоляция 3750 В).\n"
     "Оптопары в широком корпусе (10 мм) с фотоэлементом на складе JLC нет — под каждой прорезь в плате."),
    (14, 130, 1.27,
     "Q1 + Q2 IPA60R120P7: 650 В, 120 мОм каждый при 25 °C, ≈ 0,2 Ом горячий; изолированный корпус TO-220FP. Сопротивление ключа 0,24–0,4 Ом.\n"
     "Без радиатора — до ≈ 1,5 А (≈ 180 Вт, 0,3 Вт на транзистор); с общим радиатором — до 4 А (≈ 480 Вт, 3–6 Вт). Выше — симистор (ssr-ac-16a).\n"
     "Включение ≈ 5–10 мс (затворы заряжаются микроамперами), выключение — единицы мс: только включить / выключить, без ШИМ.\n"
     "Нет минимального тока и утечки, как у симистора: светодиодные лампы 110 В в выключенном состоянии не тлеют.\n"
     "Индуктивную нагрузку (моторы, трансформаторы) проверить на макете: выброс при выключении гасит только RV1 по сети.\n"
     "F1 — держатель 5 × 20 мм, предохранитель быстрый керамический 5 А (Littelfuse 0216005.MXP, C95690), вставляется вручную.\n"
     "Вариант «постоянный ток до 60 В»: Q1, Q2 — IRFB4410ZPBF (100 В, 9 мОм, C2657; фланец — сток, на радиатор через изолирующую прокладку),\n"
     "RV1 не ставить или заменить на варистор под своё напряжение; клеммы AC IN / LOAD — как есть (ключ пропускает ток в обе стороны).\n"
     "Детали сетевой зоны — только с файлом UL/CSA; проверить по каждой позиции до заказа (TLP3906 — UL 1577, файл E67349)."),
]
