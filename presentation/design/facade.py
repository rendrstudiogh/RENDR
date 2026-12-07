"""Window Census artwork: Maria and Camille hostels drawn floor by floor, one window per bed.

The floor plan is read from roomright/index.html (the HOSTELS plan: room number, beds, floor),
so the artwork always matches the site: Maria 2 floors, 48 beds; Camille 3 floors, 39 beds.

Run:  python3 -I presentation/design/facade.py <canvas-fonts dir>
Writes transparent PNGs into presentation/assets/:
  facade_free.png    title slide: some beds lit white (free), the rest dim
  facade_booked.png  closing slide: every bed booked, lit amber
"""
import json
import random
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONTS = Path(sys.argv[1])
OUT = ROOT / "presentation" / "assets"
S = 2
W, H = 3840 * S, 1300 * S
WHITE, AMBER, RED = (255, 255, 255), (242, 179, 61), (181, 18, 27)


def font(name, px):
    return ImageFont.truetype(str(FONTS / name), int(px * S))


def read_plan():
    src = (ROOT / "roomright" / "index.html").read_text()
    out = []
    for name, plan in re.findall(r'name: "(Maria|Camille)".*?plan: (\[\[.*?\]\])', src, re.S):
        rooms = json.loads(plan)
        floors = {}
        for no, beds, fl in rooms:
            floors.setdefault(fl, []).append((no, beds))
        out.append({"name": name.upper(), "floors": floors, "beds": sum(r[1] for r in rooms),
                    "lo": min(r[0] for r in rooms), "hi": max(r[0] for r in rooms)})
    return out


CELL_W, CELL_H = 50 * S, 70 * S
IN_ROOM, BETWEEN = 9 * S, 30 * S
ROW_GAP, PAD_X, PAD_TOP, PLINTH = 74 * S, 60 * S, 70 * S, 120 * S


def row_width(rooms):
    beds = sum(b for _, b in rooms)
    return beds * CELL_W + sum(b - 1 for _, b in rooms) * IN_ROOM + (len(rooms) - 1) * BETWEEN


def draw(mode, blocks):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    ground = H - 160 * S
    small, roomf = font("IBMPlexMono-Regular.ttf", 12), font("IBMPlexMono-Bold.ttf", 15)
    head, meta = font("IBMPlexMono-Bold.ttf", 30), font("IBMPlexMono-Regular.ttf", 22)
    total = sum(b["beds"] for b in blocks)
    lit = set(random.Random(87).sample(range(total), 23))
    widths = [max(row_width(r) for r in b["floors"].values()) + 2 * PAD_X for b in blocks]
    gap = 320 * S
    x0 = (W - sum(widths) - gap) / 2
    n = 0
    for b, bw in zip(blocks, widths):
        nfl = len(b["floors"])
        bh = PAD_TOP + nfl * CELL_H + (nfl - 1) * ROW_GAP + 40 * S + PLINTH
        top = ground - bh
        d.rectangle([x0, top, x0 + bw, ground], outline=WHITE + (150,), width=3 * S, fill=WHITE + (14,))
        d.rectangle([x0 - 24 * S, top - 24 * S, x0 + bw + 24 * S, top], fill=WHITE + (175,))
        dw = 110 * S
        dx = x0 + bw / 2 - dw / 2
        d.rectangle([dx, ground - PLINTH + 20 * S, dx + dw, ground], outline=WHITE + (150,), width=3 * S)
        d.line([x0, ground - PLINTH, x0 + bw, ground - PLINTH], fill=WHITE + (60,), width=S)
        for i, fl in enumerate(sorted(b["floors"], reverse=True)):   # highest floor at the top
            rooms = b["floors"][fl]
            y = top + PAD_TOP + i * (CELL_H + ROW_GAP)
            if i:
                d.line([x0, y - ROW_GAP / 2 + 6 * S, x0 + bw, y - ROW_GAP / 2 + 6 * S], fill=WHITE + (40,), width=S)
            x = x0 + (bw - row_width(rooms)) / 2
            for no, beds in rooms:
                gw = beds * CELL_W + (beds - 1) * IN_ROOM
                t = str(no)
                d.text((x + gw / 2 - d.textlength(t, font=roomf) / 2, y - 26 * S), t, font=roomf, fill=WHITE + (200,))
                for k in range(beds):
                    cx = x + k * (CELL_W + IN_ROOM)
                    on = (n in lit) if mode == "free" else True
                    col = (WHITE if mode == "free" else AMBER) + ((255,) if on else (34,))
                    edge = (WHITE if mode == "free" else AMBER) + ((255,) if on else (95,))
                    d.rounded_rectangle([cx, y, cx + CELL_W, y + CELL_H], radius=7 * S, fill=col, outline=edge, width=2 * S)
                    d.line([cx + 6 * S, y + CELL_H * 0.55, cx + CELL_W - 6 * S, y + CELL_H * 0.55], fill=RED + ((60,) if on else (0,)), width=S)
                    code = "ABCD"[k]
                    d.text((cx + CELL_W / 2 - d.textlength(code, font=small) / 2, y + CELL_H + 6 * S), code, font=small,
                           fill=WHITE + ((170,) if on else (90,)))
                    n += 1
                x += gw + BETWEEN
        d.text((x0, ground + 30 * S), b["name"], font=head, fill=WHITE + (240,))
        d.text((x0, ground + 76 * S), f"ROOMS {b['lo']}-{b['hi']}  ·  {nfl} FLOORS  ·  {b['beds']} BEDS", font=meta, fill=WHITE + (175,))
        x0 += bw + gap
    d.line([110 * S, ground, W - 110 * S, ground], fill=WHITE + (200,), width=3 * S)
    legend = f"{total} WINDOWS  ·  {total} BEDS  ·  " + ("WHITE = FREE" if mode == "free" else "EVERY BED BOOKED")
    d.text((W - 110 * S - d.textlength(legend, font=meta), ground + 76 * S), legend, font=meta, fill=WHITE + (175,))
    assert n == total == 87, n
    return img.resize((W // S, H // S), Image.LANCZOS)


if __name__ == "__main__":
    blocks = read_plan()
    OUT.mkdir(parents=True, exist_ok=True)
    free, booked = draw("free", blocks), draw("booked", blocks)
    top = max(0, free.getbbox()[1] - 30)   # crop the empty sky, same crop for both
    free.crop((0, top, free.width, free.height)).save(OUT / "facade_free.png")
    booked.crop((0, top, booked.width, booked.height)).save(OUT / "facade_booked.png")
    print("ok", [(b["name"], b["beds"], len(b["floors"])) for b in blocks])
