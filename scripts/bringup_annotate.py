"""Bring-up probe maps: the bench photos of driver 1 and LED board 1 with the probe points drawn on.

Each photo is fitted to the released board (KiCad mm) by a homography through holes found in the photo
(mounting holes, and on the driver J1/J2's pin holes), so every mark comes from a pad position in the board
file, not from pixels.

    uv run --with pillow --with numpy python scripts/bringup_annotate.py

Writes media/bringup/*-map-*.jpg.
"""
import math
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "media/bringup"
FONT = "/System/Library/Fonts/Helvetica.ttc"


def parse(pcb):
    """Footprints of a .kicad_pcb: ref -> {pad number: (x, y) in board mm}, plus the NPTH holes."""
    s = Path(pcb).read_text()
    out, holes = {}, []
    for fp in re.split(r"\n\t\(footprint ", s)[1:]:
        m = re.search(r'\(property "Reference" "([^"]+)"', fp)
        ref = m.group(1) if m else "?"
        at = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", fp)
        x, y, r = float(at.group(1)), float(at.group(2)), float(at.group(3) or 0)
        a = math.radians(r)
        pads = {}
        for pm in re.finditer(r'\(pad "([^"]*)" (\w+) (\w+)\s*\(at ([-\d.]+) ([-\d.]+)', fp):
            px, py = float(pm.group(4)), float(pm.group(5))
            g = (x + px * math.cos(a) + py * math.sin(a), y - px * math.sin(a) + py * math.cos(a))
            if pm.group(2) == "np_thru_hole":
                holes.append(g)
            else:
                pads[pm.group(1)] = g
        out[ref] = {"at": (x, y), "pads": pads}
    return out, holes


def dark_centroid(gray, x, y, w, thr=70):
    a = np.asarray(gray)[int(y - w):int(y + w), int(x - w):int(x + w)]
    ys, xs = np.nonzero(a < thr)
    return x - w + xs.mean(), y - w + ys.mean()


def homography(src, dst):
    rows = []
    for (x, y), (u, v) in zip(src, dst):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u])
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    _, _, vt = np.linalg.svd(np.array(rows))
    return vt[-1].reshape(3, 3)


def project(H, p):
    u, v, w = H @ np.array([p[0], p[1], 1.0])
    return u / w, v / w


class Sheet:
    def __init__(self, photo, pcb, refs, title, width=None):
        self.im = ImageOps.exif_transpose(Image.open(photo)).convert("RGB")
        if width:
            self.im = self.im.resize((width, round(self.im.height * width / self.im.width)), Image.LANCZOS)
        gray = self.im.convert("L")
        self.fp, _ = parse(pcb)
        src, dst = [], []
        for board_xy, (gx, gy, w) in refs:
            src.append(board_xy)
            dst.append(dark_centroid(gray, gx, gy, w))
        self.H = homography(src, dst)
        self.err = max(math.dist(project(self.H, s), d) for s, d in zip(src, dst))
        # white band on top for the title
        band = 150
        canvas = Image.new("RGB", (self.im.width, self.im.height + band), "white")
        canvas.paste(self.im, (0, band))
        self.im, self.dy = canvas, band
        self.d = ImageDraw.Draw(self.im)
        self.f = ImageFont.truetype(FONT, 34)
        self.fb = ImageFont.truetype(FONT, 44)
        self.d.text((24, 20), title[0], font=self.fb, fill="black")
        self.d.text((24, 80), title[1], font=self.f, fill=(60, 60, 60))

    def xy(self, ref, pad=None):
        p = self.fp[ref]["pads"][pad] if pad else self.fp[ref]["at"]
        u, v = project(self.H, p)
        return u, v + self.dy

    def mark(self, ref, pad, label, at, colour, r=16):
        """Ring a pad (or a part, pad=None) and lead a label to `at` (photo px, before the title band)."""
        self.mark_at(self.xy(ref, pad), label, at, colour, r)

    def mark_board(self, board_xy, label, at, colour, r=16):
        u, v = project(self.H, board_xy)
        self.mark_at((u, v + self.dy), label, at, colour, r)

    def mark_at(self, xy, label, at, colour, r):
        x, y = xy
        lx, ly = at[0], at[1] + self.dy
        self.d.ellipse([x - r, y - r, x + r, y + r], outline=colour, width=5)
        tw, th = self.d.multiline_textbbox((0, 0), label, font=self.f)[2:]
        bx0, by0 = lx - 10, ly - 8
        bx1, by1 = lx + tw + 10, ly + th + 12
        # leader from the ring to the nearest box edge
        tx = min(max(x, bx0), bx1)
        ty = min(max(y, by0), by1)
        ang = math.atan2(ty - y, tx - x)
        self.d.line([x + r * math.cos(ang), y + r * math.sin(ang), tx, ty], fill=colour, width=4)
        self.d.rounded_rectangle([bx0, by0, bx1, by1], radius=8, fill="white", outline=colour, width=4)
        self.d.multiline_text((lx, ly), label, font=self.f, fill="black")

    def save(self, name):
        path = OUT / name
        self.im.save(path, "JPEG", quality=88, optimize=True)
        print(f"{path.relative_to(ROOT)}  fit error {self.err:.1f} px")


RED, GREEN, BLUE = (220, 30, 30), (20, 150, 40), (30, 80, 230)
BLACK, ORANGE, PURPLE = (20, 20, 20), (235, 120, 0), (150, 40, 170)


def led_sheet():
    pcb = ROOT / "releases/led/v2.0/kicad/led.kicad_pcb"
    photo = OUT / "2026-12-06-led-v2.0-1-front.jpg"
    # mounting holes H1-H3 and the 6.4 mm wire hole, located by eye on the photo (px), refined by centroid
    refs = [((133.546, 90.5), (921, 661, 45)), ((166.454, 90.5), (926, 1432, 45)),
            ((150, 119), (248, 1050, 45)), ((150, 100), (696, 1042, 70))]
    s = Sheet(photo, pcb, refs, ("LED board 1, step 2: checks 4 and 5",
                                 "4: each pad to bare aluminium (hole wall) = OL.   5: 3.0 V, 10 mA limit, + on X+, - on X-: glows"))
    # TP1..TP6 = R+ R- G+ G- B+ B- (PRODUCTION.md harness)
    s.mark("TP1", "1", "R+  (supply +)", (1060, 1180), RED)
    s.mark("TP2", "1", "R-  (supply -)", (1060, 820), RED)
    s.mark("TP3", "1", "G+  (supply +)", (560, 600), GREEN)
    s.mark("TP4", "1", "G-  (supply -)", (130, 840), GREEN)
    s.mark("TP5", "1", "B+  (supply +)", (90, 1180), BLUE)
    s.mark("TP6", "1", "B-  (supply -)", (560, 1500), BLUE)
    for ref, at in (("H1", (1000, 1560)), ("H2", (1000, 520))):
        s.mark(ref, None, "bare aluminium: hole wall\n(check 4: black probe)", at, BLACK, r=46)
    s.save("2026-12-06-led-v2.0-1-map-step2.jpg")


def driver_sheets():
    pcb = ROOT / "releases/driver/v2.4/kicad/driver.kicad_pcb"
    photo = OUT / "2026-12-06-driver-v2.4-1-front.jpg"
    refs = [((140.474, 94.5), (654, 724, 46)), ((159.526, 94.5), (1110, 990, 46)), ((150, 111), (647, 1243, 46)),
            ((134.363, 88.085), (580, 482, 14)), ((133.113, 90.25), (524, 514, 14)), ((131.863, 92.415), (469, 549, 14)),
            ((168.137, 92.415), (1336, 1058, 14)), ((166.887, 90.25), (1336, 988, 14)), ((165.637, 88.085), (1336, 922, 14))]
    s = Sheet(photo, pcb, refs, ("Driver 1: power and current (steps 3 to 5)",
                                 "Supply on J1 (pin 1 +12 V, pin 3 GND). +5V at U1 pin 8 or R11. LED current: mV across R1/R2/R3."))
    s.mark("J1", "1", "J1 pin 1: +12 V (square)", (40, 300), ORANGE)
    s.mark("J1", "2", "J1 pin 2: DATA in", (40, 400), PURPLE)
    s.mark("J1", "3", "J1 pin 3: GND", (40, 560), BLACK)
    s.mark("J2", "1", "J2 pin 1: +12 V", (1110, 1150), ORANGE)
    s.mark("J2", "3", "J2 pin 3: GND", (1120, 820), BLACK)
    s.mark("U1", "8", "U1 pin 8: +5V\n4.8-5.2 V", (840, 1240), ORANGE)
    s.mark("R11", "1", "R11, +5V end", (330, 1830), ORANGE)
    s.mark("R11", "2", "R11, GND end", (900, 1870), BLACK)
    s.mark("R1", None, "R1 red: 100 mV\n= 455 mA", (720, 220), RED, r=34)
    s.mark("R2", None, "R2 green", (330, 1150), GREEN, r=34)
    s.mark("R3", None, "R3 blue", (1180, 1240), BLUE, r=34)
    for ref, at in (("D1", (1150, 360)), ("D2", (40, 760)), ("D3", (1130, 1770))):
        s.mark(ref, None, f"{ref}: hottest part", at, (120, 120, 120), r=30)
    s.save("2026-12-06-driver-v2.4-1-map-power.jpg")

    s = Sheet(photo, pcb, refs, ("Driver 1: data and DIM (steps 4, 6 and 8)",
                                 "Scope DIM at U6 pins 2/4/6. Data: J1.2 -> R10 -> U7 pin 2 (= D5 anode) -> U1 pin 6 -> J2.2"))
    s.mark("J1", "2", "J1 pin 2: DATA in", (40, 330), PURPLE)
    s.mark("D5", "2", "D5 anode = U7 pin 2\n(step 8: <= 5.4 V)", (730, 180), PURPLE)
    s.mark("R10", None, "R10 1k (step 8: temp)", (60, 470), PURPLE, r=20)
    s.mark("U1", "6", "U1 pin 6: DIN 5 V", (900, 1180), PURPLE)
    s.mark("U6", "6", "U6 pin 6: DIM blue", (40, 1540), BLUE)
    s.mark("U6", "4", "U6 pin 4: DIM green", (40, 1660), GREEN)
    s.mark("U6", "2", "U6 pin 2: DIM red", (40, 1780), RED)
    s.mark("U1", "5", "U1 pin 5: DOUT", (980, 1340), PURPLE)
    s.mark("J2", "2", "J2 pin 2: DATA out", (1080, 860), PURPLE)
    s.mark("J1", "3", "J1 pin 3: GND (scope ground)", (40, 600), BLACK)
    s.save("2026-12-06-driver-v2.4-1-map-signals.jpg")


def back_sheet():
    """J1/J2 on the driver's back, drawn on the assembly map (seen from the back, so mirrored)."""
    pcb = ROOT / "releases/driver/v2.4/kicad/driver.kicad_pcb"
    render = ROOT / "docs/previews/driver/assembly-back.png"
    refs = [((140.474, 94.5), (1035, 585, 30)), ((159.526, 94.5), (463, 585, 30)), ((150, 111), (749, 1079, 30)),
            ((134.363, 88.085), (1219, 392, 14)), ((133.113, 90.25), (1257, 457, 14)), ((131.863, 92.415), (1294, 522, 14)),
            ((168.137, 92.415), (206, 522, 14)), ((166.887, 90.25), (243, 457, 14)), ((165.637, 88.085), (281, 392, 14))]
    s = Sheet(render, pcb, refs, ("Driver back: fit J1 and J2 (B3B-XH-A), solder on the front",
                                  "Pins sit off-centre: the wall with the two slots goes to the board edge, the solid wall to the centre"),
              width=1500)
    for ref, name, at_pin, at_wall in (("J1", "J1 IN", (1010, 150), (1120, 800)), ("J2", "J2 OUT", (40, 150), (40, 800))):
        s.mark(ref, "1", f"{name} pin 1: +12 V\n(square pad, triangle)", at_pin, ORANGE)
        s.mark(ref, "3", f"{name} pin 3: GND", (at_pin[0], at_pin[1] + 120), BLACK)
        x, y = s.fp[ref]["pads"]["2"]
        k = 22.6 / math.hypot(x - 150, y - 100)  # the slotted wall, out towards the edge (pins at r 19.5)
        s.mark_board((150 + (x - 150) * k, 100 + (y - 100) * k), "slotted wall\nto the edge", at_wall, (200, 0, 120), r=22)
    s.save("driver-v2.4-map-back-j1-j2.jpg")


if __name__ == "__main__":
    led_sheet()
    driver_sheets()
    back_sheet()
