"""Pictures for README.md: images/<module>-schematic.svg and images/<module>-3d-{iso,top,bottom}.png.

    python -X utf8 tools/gallery.py [module ...]        # all modules by default

Schematics are exported without the drawing sheet, cropped to their content and put on a white background
(GitHub shows transparent SVG on a dark page otherwise).  The crop is measured on a headless browser screenshot.
Needs Pillow, KiCad 10 and Google Chrome or Microsoft Edge (Edge with startup boost running ignores --headless).
Boards are rendered only for modules that have a .kicad_pcb.
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "images")
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
BROWSER = next(p for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if os.path.exists(p))
PX = 6                                     # screenshot pixels per millimetre
ZOOM = {"buck-boost": "0.5"}               # camera of the iso view: small boards with tall headers need more room
MARGIN = 4                                 # mm of white around the drawing


def run(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"{os.path.basename(cmd[0])}: {(r.stderr or r.stdout).strip()[-400:]}")


def crop(im, pad):
    """Bounding box of everything that differs from the corner colour."""
    rgb = im.convert("RGB")
    box = ImageChops.difference(rgb, Image.new("RGB", rgb.size, rgb.getpixel((0, 0)))).getbbox()
    return (max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad))


def schematic(name, prj):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        run(CLI, "sch", "export", "svg", "--exclude-drawing-sheet", "--no-background-color", "-o", tmp,
            os.path.join(prj, name + ".kicad_sch"))
        svg = open(glob.glob(os.path.join(tmp, "*.svg"))[0], encoding="utf-8").read()
        w, h = map(float, re.search(r'viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)\s*"', svg).groups())
        page, shot = os.path.join(tmp, "p.html"), os.path.join(tmp, "p.png")
        body = svg[svg.index("<svg"):]
        with open(page, "w", encoding="utf-8") as f:
            f.write(f"<meta charset=utf-8><style>body{{margin:0;background:#fff}}svg{{display:block;width:{w * PX}px;"
                    f"height:{h * PX}px}}</style>{body}")
        run(BROWSER, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}\\profile",
            f"--window-size={int(w * PX)},{int(h * PX)}", f"--screenshot={shot}", "file:///" + page.replace("\\", "/"))
        with Image.open(shot) as im:
            x0, y0, x1, y1 = (v / PX for v in crop(im, MARGIN * PX))
    head = re.search(r"<svg[^>]*>", svg, re.S).group(0)
    new = re.sub(r'viewBox="[^"]*"', f'viewBox="{x0:.2f} {y0:.2f} {x1 - x0:.2f} {y1 - y0:.2f}"', head)
    new = re.sub(r'width="[^"]*"', f'width="{x1 - x0:.2f}mm"', new, count=1)
    new = re.sub(r'height="[^"]*"', f'height="{y1 - y0:.2f}mm"', new, count=1)
    back = f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{x1 - x0:.2f}" height="{y1 - y0:.2f}" fill="#ffffff"/>'
    with open(os.path.join(OUT, f"{name}-schematic.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg.replace(head, new + "\n" + back, 1))


def board(name, prj):
    pcb = os.path.join(prj, name + ".kicad_pcb")
    if not os.path.exists(pcb):
        return
    views = {"iso": ["--rotate", "-45,0,30", "--perspective", "--zoom", ZOOM.get(name, "0.72")], "top": ["--side", "top"], "bottom": ["--side", "bottom"]}
    for view, args in views.items():
        out = os.path.join(OUT, f"{name}-3d-{view}.png")
        run(CLI, "pcb", "render", "--quality", "high", "--background", "transparent", "--width", "1600",
            "--height", "1200", *args, "-o", out, pcb)
        with Image.open(out) as im:
            cut = im.crop(im.getchannel("A").getbbox())
        cut.save(out, optimize=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(OUT, exist_ok=True)
    for name in sys.argv[1:] or sorted(os.listdir(os.path.join(ROOT, "modules"))):
        prj = os.path.join(ROOT, "modules", name)
        schematic(name, prj)
        board(name, prj)
        print("готово:", name, flush=True)


if __name__ == "__main__":
    main()
