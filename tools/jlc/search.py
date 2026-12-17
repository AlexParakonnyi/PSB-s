"""Search the JLCPCB assembly parts library: LCSC code, Basic/Extended, stock, price.

    python tools/jlc/search.py LIS2DW12TR "ESP32-C6-MINI" n=5
    python tools/jlc/search.py -f keywords.txt

Plain Python, needs internet.  Uses the same (unofficial) endpoint as the jlcpcb.com parts page, so the
stock is the JLC *assembly* stock, not LCSC retail.  B = Basic, E = Extended, P = Preferred extended.
STD-ONLY = part is placed only in Standard PCBA (needs a board or panel >= 70 x 70 mm with edge rails).
"""
import json
import sys
import urllib.request

URL = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"


def search(keyword, n=8):
    body = json.dumps({"keyword": keyword, "currentPage": 1, "pageSize": n}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json",
                                                          "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    info = (d.get("data") or {}).get("componentPageInfo") or {}
    return info.get("list") or []


def price(c, qty=10):
    """Unit price (USD) at the tier that covers qty pieces."""
    best = None
    for p in c.get("componentPrices") or []:
        if (p.get("startNumber") or 0) <= qty:
            best = p.get("productPrice")
    return best


def main(args):
    if args[:1] == ["-f"]:
        args = [l.strip() for l in open(args[1], encoding="utf-8") if l.strip() and not l.startswith("#")]
    n = 8
    for kw in args:
        if kw.startswith("n="):
            n = int(kw[2:])
            continue
        print(f"=== {kw}")
        try:
            for c in search(kw, n):
                lib = "B" if c.get("componentLibraryType") == "base" else ("P" if c.get("preferredComponentFlag") else "E")
                p = price(c)
                # componentProductType: 0 — Economic и Standard PCBA, 2 — только Standard (панель ≥ 70 × 70 мм)
                std = "STD-ONLY" if c.get("componentProductType") == 2 else "eco+std "
                print(f"  {c.get('componentCode'):>10} {lib} {std} stock={c.get('stockCount'):>8} "
                      f"${p if p is not None else '?':<7} {c.get('componentModelEn')} | "
                      f"{c.get('componentSpecificationEn')} | {(c.get('describe') or '')[:90]}")
        except Exception as e:  # noqa: BLE001
            print("  ERROR", e)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
