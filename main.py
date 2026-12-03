# news-image-20261203 r1 — "Thursday 3 December 2026: The World in One Day"
# Pure stdlib Python. Draws a 1024x1024 newspaper-style infographic PNG.
# All art is flat vector shapes drawn here at run time; the bitmap font below
# is an original 5x7 design written for this entry.
import os, struct, zlib

W, H = 1024, 1024
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

# ---- palette: cream paper, black ink, navy, red -------------------------
PAPER  = (247, 243, 232)
INK    = (24, 22, 18)
NAVY   = (31, 58, 95)
RED    = (163, 22, 33)
GREEN  = (46, 125, 50)
AMBER  = (176, 124, 0)
BLUE   = (36, 90, 160)
GREY   = (110, 104, 90)
LGREY  = (228, 222, 206)
WHITE  = (255, 255, 255)
SKY    = (178, 205, 224)
SEA    = (126, 168, 205)
LAND   = (122, 158, 96)
DARK   = (52, 52, 48)
GOLD   = (201, 162, 39)
ORANGE = (214, 110, 44)
BROWN  = (120, 82, 52)

# ---- framebuffer + PNG writer -------------------------------------------
fb = bytearray(W * H * 3)
for i in range(0, W * H * 3, 3):
    fb[i], fb[i+1], fb[i+2] = PAPER

def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        fb[i], fb[i+1], fb[i+2] = c

def rect(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            j = base + (xx - x0) * 3
            fb[j], fb[j+1], fb[j+2] = c

def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                   (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r:
                    px(cx + dx, cy + dy, c)

def hline(x, y, w, c):
    rect(x, y, w, 1, c)

def vline(x, y, h, c):
    rect(x, y, 1, h, c)

def line(x0, y0, x1, y1, c, t=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err, x, y = dx - dy, x0, y0
    while True:
        for a in range(t):
            for b in range(t):
                px(x + a, y + b, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy; x += sx
        if e2 < dx:
            err += dx; y += sy

def circle(cx, cy, r, c, fill=True):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = dx * dx + dy * dy
            if fill:
                if d <= r * r:
                    px(cx + dx, cy + dy, c)
            else:
                if r * r - 2 * r < d <= r * r:
                    px(cx + dx, cy + dy, c)

def poly(points, c):
    # scanline fill for a simple polygon
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

def save_png(path):
    raw = b"".join(b"\x00" + bytes(fb[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(raw, 6))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)

# ---- original 5x7 bitmap font (rows are 5-bit strings) ------------------
FONT = {}
def _g(ch, rows):
    FONT[ch] = rows

_g("A", ["01110","10001","10001","11111","10001","10001","10001"])
_g("B", ["11110","10001","10001","11110","10001","10001","11110"])
_g("C", ["01110","10001","10000","10000","10000","10001","01110"])
_g("D", ["11110","10001","10001","10001","10001","10001","11110"])
_g("E", ["11111","10000","10000","11110","10000","10000","11111"])
_g("F", ["11111","10000","10000","11110","10000","10000","10000"])
_g("G", ["01110","10001","10000","10111","10001","10001","01111"])
_g("H", ["10001","10001","10001","11111","10001","10001","10001"])
_g("I", ["01110","00100","00100","00100","00100","00100","01110"])
_g("J", ["00111","00010","00010","00010","00010","10010","01100"])
_g("K", ["10001","10010","10100","11000","10100","10010","10001"])
_g("L", ["10000","10000","10000","10000","10000","10000","11111"])
_g("M", ["10001","11011","10101","10101","10001","10001","10001"])
_g("N", ["10001","11001","10101","10011","10001","10001","10001"])
_g("O", ["01110","10001","10001","10001","10001","10001","01110"])
_g("P", ["11110","10001","10001","11110","10000","10000","10000"])
_g("Q", ["01110","10001","10001","10001","10101","10010","01101"])
_g("R", ["11110","10001","10001","11110","10100","10010","10001"])
_g("S", ["01111","10000","10000","01110","00001","00001","11110"])
_g("T", ["11111","00100","00100","00100","00100","00100","00100"])
_g("U", ["10001","10001","10001","10001","10001","10001","01110"])
_g("V", ["10001","10001","10001","10001","10001","01010","00100"])
_g("W", ["10001","10001","10001","10101","10101","11011","10001"])
_g("X", ["10001","10001","01010","00100","01010","10001","10001"])
_g("Y", ["10001","10001","01010","00100","00100","00100","00100"])
_g("Z", ["11111","00001","00010","00100","01000","10000","11111"])
_g("0", ["01110","10001","10011","10101","11001","10001","01110"])
_g("1", ["00100","01100","00100","00100","00100","00100","01110"])
_g("2", ["01110","10001","00001","00110","01000","10000","11111"])
_g("3", ["11111","00010","00100","00010","00001","10001","01110"])
_g("4", ["00010","00110","01010","10010","11111","00010","00010"])
_g("5", ["11111","10000","11110","00001","00001","10001","01110"])
_g("6", ["00110","01000","10000","11110","10001","10001","01110"])
_g("7", ["11111","00001","00010","00100","01000","01000","01000"])
_g("8", ["01110","10001","10001","01110","10001","10001","01110"])
_g("9", ["01110","10001","10001","01111","00001","00010","01100"])

_g("a", ["00000","00000","01110","00001","01111","10001","01111"])
_g("b", ["10000","10000","11110","10001","10001","10001","11110"])
_g("c", ["00000","00000","01110","10000","10000","10001","01110"])
_g("d", ["00001","00001","01111","10001","10001","10001","01111"])
_g("e", ["00000","00000","01110","10001","11111","10000","01110"])
_g("f", ["00110","01000","01000","11110","01000","01000","01000"])
_g("g", ["00000","01111","10001","10001","01111","00001","01110"])
_g("h", ["10000","10000","11110","10001","10001","10001","10001"])
_g("i", ["00100","00000","01100","00100","00100","00100","01110"])
_g("j", ["00010","00000","00110","00010","00010","00010","01100"])
_g("k", ["10000","10000","10010","10100","11000","10100","10010"])
_g("l", ["01100","00100","00100","00100","00100","00100","01110"])
_g("m", ["00000","00000","11010","10101","10101","10101","10101"])
_g("n", ["00000","00000","11110","10001","10001","10001","10001"])
_g("o", ["00000","00000","01110","10001","10001","10001","01110"])
_g("p", ["00000","11110","10001","10001","11110","10000","10000"])
_g("q", ["00000","01111","10001","10001","01111","00001","00001"])
_g("r", ["00000","00000","10110","11001","10000","10000","10000"])
_g("s", ["00000","00000","01111","10000","01110","00001","11110"])
_g("t", ["01000","01000","11100","01000","01000","01000","00110"])
_g("u", ["00000","00000","10001","10001","10001","10010","01101"])
_g("v", ["00000","00000","10001","10001","10001","01010","00100"])
_g("w", ["00000","00000","10001","10101","10101","10101","01010"])
_g("x", ["00000","00000","10001","01010","00100","01010","10001"])
_g("y", ["00000","10001","10001","01111","00001","00010","01100"])
_g("z", ["00000","00000","11111","00010","00100","01000","11111"])
_g(" ", ["00000","00000","00000","00000","00000","00000","00000"])
_g(".", ["00000","00000","00000","00000","00000","01100","01100"])
_g(",", ["00000","00000","00000","00000","01100","00100","01000"])
_g(":", ["00000","01100","01100","00000","01100","01100","00000"])
_g(";", ["00000","01100","01100","00000","01100","00100","01000"])
_g("!", ["00100","00100","00100","00100","00100","00000","00100"])
_g("?", ["01110","10001","00001","00110","00100","00000","00100"])
_g("-", ["00000","00000","00000","01110","00000","00000","00000"])
_g("'", ["00100","00100","01000","00000","00000","00000","00000"])
_g('"', ["01010","01010","01010","00000","00000","00000","00000"])
_g("(", ["00010","00100","01000","01000","01000","00100","00010"])
_g(")", ["01000","00100","00010","00010","00010","00100","01000"])
_g("/", ["00001","00010","00010","00100","01000","01000","10000"])
_g("%", ["11001","11010","00010","00100","01000","01011","10011"])
_g("$", ["00100","01111","10100","01110","00101","11110","00100"])
_g("&", ["01100","10010","10100","01000","10101","10010","01101"])
_g("+", ["00000","00100","00100","01110","00100","00100","00000"])
_g("=", ["00000","00000","11111","00000","11111","00000","00000"])
_g("*", ["00000","10101","01110","11111","01110","10101","00000"])
_g("#", ["01010","01010","11111","01010","11111","01010","01010"])
_g("@", ["01110","10001","10111","10101","10110","10000","01110"])
_g("\u00b7", ["00000","00000","00000","01100","01100","00000","00000"])
_g("\u20ac", ["00110","01001","10000","11110","10000","10001","00110"])
_g("\u2014", ["00000","00000","00000","11111","00000","00000","00000"])
_g("\u2013", ["00000","00000","00000","01110","00000","00000","00000"])
_g("\u2019", ["00100","00100","01000","00000","00000","00000","00000"])
_g("\u201c", ["01010","01010","01010","00000","00000","00000","00000"])
_g("\u201d", ["01010","01010","01010","00000","00000","00000","00000"])
_g("\u2026", ["00000","00000","00000","00000","10101","00000","00000"])
_g("<", ["00010","00100","01000","10000","01000","00100","00010"])
_g(">", ["01000","00100","00010","00001","00010","00100","01000"])
_g("[", ["01110","01000","01000","01000","01000","01000","01110"])
_g("]", ["01110","00010","00010","00010","00010","00010","01110"])
_g("_", ["00000","00000","00000","00000","00000","00000","11111"])

# ---- text helpers --------------------------------------------------------
def text_w(s, sc):
    return len(s) * 6 * sc - sc

def draw_text(x, y, s, sc, c, align="l"):
    if align == "c":
        x -= text_w(s, sc) // 2
    elif align == "r":
        x -= text_w(s, sc)
    cx = x
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            g = FONT["?"]
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == "1":
                    rect(cx + col * sc, y + r * sc, sc, sc, c)
        cx += 6 * sc
    return cx

def wrap(s, sc, maxw):
    words, lines, cur = s.split(" "), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_w(t, sc) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

def draw_lines(x, y, lines, sc, c, lh, align="l"):
    for ln in lines:
        draw_text(x, y, ln, sc, c, align)
        y += lh
    return y

def badge(x, y, s, bg, fg=WHITE, sc=1):
    w = text_w(s, sc) + 10
    rrect(x, y, w, 12, 3, bg)
    draw_text(x + 5, y + 2, s, sc, fg)
    return w

def tagline(x, y, s, sc=1, c=RED):
    return draw_text(x, y, s, sc, c)

# ---- 13 flat scenes (each draws inside x,y,w,h) --------------------------
def scene_train(x, y, w, h):  # 1 Kim's Beijing visit: green train + red hall
    rect(x, y, w, h, (214, 232, 196))
    rect(x, y + h - 18, w, 18, (140, 168, 110))
    poly([(x + w - 95, y + 26), (x + w - 70, y + 6), (x + w - 45, y + 26)], RED)
    rect(x + w - 100, y + 26, 60, 34, (178, 60, 48))
    rect(x + w - 92, y + 34, 10, 12, GOLD)
    rect(x + w - 70, y + 34, 10, 12, GOLD)
    rect(x + w - 48, y + 34, 10, 12, GOLD)
    rect(x + 6, y + h - 44, w - 12, 26, (34, 94, 52))
    for i in range(5):
        rect(x + 14 + i * 34, y + h - 40, 22, 12, SKY)
    circle(x + 22, y + h - 12, 6, DARK)
    circle(x + w - 26, y + h - 12, 6, DARK)
    rect(x, y + h - 6, w, 6, DARK)

def scene_un(x, y, w, h):  # 2 UN building + scales of justice
    rect(x, y, w, h, (200, 214, 226))
    rect(x + w // 2 - 34, y + 8, 68, h - 26, (240, 240, 236))
    for i in range(6):
        rect(x + w // 2 - 28 + i * 10, y + 14, 6, h - 40, NAVY)
    rect(x + w // 2 - 40, y + 2, 80, 8, NAVY)
    line(x + 22, y + h - 8, x + 22, y + h - 26, INK, 2)
    line(x + 8, y + h - 26, x + 36, y + h - 26, INK, 2)
    poly([(x + 5, y + h - 20), (x + 15, y + h - 20), (x + 10, y + h - 12)], INK)
    poly([(x + 29, y + h - 20), (x + 39, y + h - 20), (x + 34, y + h - 12)], INK)
    circle(x + w - 24, y + 16, 10, NAVY)
    rect(x + w - 34, y + 14, 20, 4, WHITE)

def scene_kyiv(x, y, w, h):  # 3 night city + smoke + embassy flag
    rect(x, y, w, h, (26, 32, 58))
    circle(x + w - 22, y + 14, 9, (232, 226, 190))
    for i, bh in enumerate((34, 52, 44, 62, 40, 56)):
        bx = x + 6 + i * 30
        rect(bx, y + h - 18 - bh, 24, bh + 18, (58, 66, 96))
        for wy in range(3):
            rect(bx + 5, y + h - 12 - bh + wy * 12, 5, 6, GOLD)
    poly([(x + 40, y + 18), (x + 58, y + 34), (x + 76, y + 18)], (90, 90, 88))
    circle(x + 58, y + 22, 12, (120, 120, 118))
    circle(x + 70, y + 14, 9, (140, 140, 138))
    rect(x + 8, y + h - 30, 3, 22, INK)
    rect(x + 11, y + h - 30, 16, 10, (0, 91, 187))
    rect(x + 11, y + h - 20, 16, 5, GOLD)
    rect(x, y + h - 6, w, 6, DARK)

def scene_boat(x, y, w, h):  # 4 boat + lifebuoy
    rect(x, y, w, h, SKY)
    rect(x, y + h // 2 + 8, w, h // 2 - 8, (52, 110, 158))
    for i in range(4):
        rect(x + 8 + i * 52, y + h // 2 + 16 + (i % 2) * 8, 30, 3, WHITE)
    poly([(x + 30, y + h - 26), (x + w - 34, y + h - 26),
          (x + w - 44, y + h - 8), (x + 40, y + h - 8)], (146, 74, 44))
    rect(x + w // 2 - 4, y + 12, 4, h - 40, BROWN)
    poly([(x + w // 2, y + 14), (x + w // 2 + 34, y + 30), (x + w // 2, y + 30)], WHITE)
    circle(x + w - 30, y + 22, 15, WHITE)
    circle(x + w - 30, y + 22, 10, RED)
    circle(x + w - 30, y + 22, 5, SKY)

def scene_sat(x, y, w, h):  # 5 satellite over desert
    rect(x, y, w, h, (20, 28, 52))
    for sx, sy in ((18, 14), (60, 8), (120, 20), (170, 10), (30, 34), (150, 34)):
        px(x + sx, y + sy, WHITE); px(x + sx + 1, y + sy, WHITE)
    rect(x, y + h - 26, w, 26, (206, 164, 110))
    poly([(x + 20, y + h - 26), (x + 44, y + h - 44), (x + 68, y + h - 26)], (170, 128, 80))
    poly([(x + 120, y + h - 26), (x + 150, y + h - 50), (x + 180, y + h - 26)], (170, 128, 80))
    cx, cy = x + w // 2, y + 26
    rect(cx - 34, cy - 4, 20, 8, NAVY)
    rect(cx + 14, cy - 4, 20, 8, NAVY)
    rect(cx - 12, cy - 8, 24, 16, GOLD)
    circle(cx, cy, 4, RED)
    line(cx - 8, cy + 8, cx - 16, cy + 18, WHITE, 1)
    line(cx + 8, cy + 8, cx + 18, cy + 20, WHITE, 1)

def scene_capitol(x, y, w, h):  # 6 Capitol dome
    rect(x, y, w, h, (206, 222, 232))
    rect(x + 10, y + h - 22, w - 20, 22, (240, 238, 228))
    for i in range(7):
        rect(x + 18 + i * 26, y + h - 40, 12, 18, WHITE)
        rect(x + 18 + i * 26, y + h - 40, 12, 4, NAVY)
    cx = x + w // 2
    poly([(cx - 52, y + h - 40), (cx + 52, y + h - 40), (cx + 40, y + 34),
          (cx - 40, y + 34)], (236, 234, 224))
    circle(cx, y + 26, 22, WHITE)
    rect(cx - 2, y + 2, 4, 8, NAVY)
    rect(cx - 26, y + h - 40, 52, 6, NAVY)
    rect(x, y + h - 6, w, 6, (120, 128, 110))

def scene_border(x, y, w, h):  # 7 closed border barrier + flag
    rect(x, y, w, h, (216, 226, 210))
    rect(x, y + h - 20, w, 20, (150, 158, 140))
    rect(x + 8, y + 8, 3, h - 28, INK)
    rect(x + 11, y + 8, 30, 8, NAVY)
    rect(x + 11, y + 16, 30, 8, DARK)
    rect(x + 11, y + 24, 30, 8, WHITE)
    for i in range(6):
        rect(x + 52 + i * 22, y + h - 52, 14, 26, (200, 60, 50) if i % 2 else WHITE)
    rect(x + 48, y + h - 58, w - 60, 6, DARK)
    rect(x + w - 26, y + h - 58, 6, 38, DARK)
    rect(x + 52, y + h - 58, 6, 38, DARK)
    circle(x + w - 14, y + 16, 9, RED)
    line(x + w - 14, y + 16, x + w - 24, y + 26, RED, 2)
    line(x + w - 14, y + 16, x + w - 4, y + 26, RED, 2)

def scene_parl(x, y, w, h):  # 8 parliament building
    rect(x, y, w, h, (222, 214, 190))
    rect(x + 14, y + h - 34, w - 28, 34, (178, 52, 44))
    for i in range(6):
        rect(x + 24 + i * 30, y + h - 28, 12, 20, (240, 226, 200))
    cx = x + w // 2
    poly([(cx - 46, y + h - 34), (cx + 46, y + h - 34), (cx, y + 16)], (150, 40, 34))
    circle(cx, y + 30, 12, GOLD)
    rect(cx - 2, y + 8, 4, 12, GOLD)
    rect(x + 6, y + h - 10, w - 12, 10, (120, 100, 80))
    rect(x + w - 52, y + 10, 40, 14, NAVY)
    rect(x + w - 48, y + 13, 8, 8, WHITE)

def scene_chess(x, y, w, h):  # 9 chessboard + clock
    rect(x, y, w, h, (226, 214, 188))
    bx, by, s = x + 10, y + 8, 12
    for r in range(4):
        for c in range(4):
            rect(bx + c * s * 2 + (r % 2) * s, by + r * s * 2, s, s, INK)
            rect(bx + c * s * 2 + ((r + 1) % 2) * s, by + r * s * 2 + s, s, s, INK)
    rect(bx, by, 96, 96, (240, 232, 210))
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                rect(bx + c * 12, by + r * 12, 12, 12, INK)
    circle(bx + 30, by + 78, 8, WHITE)
    circle(bx + 66, by + 18, 8, DARK)
    circle(bx + 42, by + 30, 6, WHITE)
    rect(x + w - 62, y + h - 34, 52, 30, (60, 52, 44))
    circle(x + w - 48, y + h - 20, 9, WHITE)
    circle(x + w - 26, y + h - 20, 9, WHITE)
    line(x + w - 48, y + h - 20, x + w - 48, y + h - 27, INK, 1)
    line(x + w - 26, y + h - 20, x + w - 22, y + h - 24, INK, 1)

def scene_bus(x, y, w, h):  # 10 red bus + mountains
    rect(x, y, w, h, (196, 216, 228))
    poly([(x, y + h - 30), (x + 46, y + 16), (x + 92, y + h - 30)], (96, 128, 96))
    poly([(x + 70, y + h - 30), (x + 130, y + 8), (x + 190, y + h - 30)], (70, 100, 74))
    rect(x + 14, y + h - 40, w - 28, 26, (178, 52, 44))
    for i in range(4):
        rect(x + 22 + i * 40, y + h - 34, 26, 10, SKY)
    circle(x + 34, y + h - 10, 7, DARK)
    circle(x + w - 38, y + h - 10, 7, DARK)
    rect(x, y + h - 6, w, 6, DARK)

def scene_storm(x, y, w, h):  # 11 storm cloud + rain
    rect(x, y, w, h, (168, 180, 196))
    circle(x + 40, y + 30, 18, (80, 88, 100))
    circle(x + 66, y + 22, 22, (70, 78, 92))
    circle(x + 94, y + 32, 16, (80, 88, 100))
    rect(x + 24, y + 34, 88, 14, (70, 78, 92))
    for i in range(7):
        rx = x + 22 + i * 22
        line(rx, y + 52, rx - 6, y + 66, BLUE, 2)
        line(rx + 8, y + 62, rx + 2, y + 76, BLUE, 2)
    poly([(x + 130, y + 14), (x + 142, y + 34), (x + 132, y + 34),
          (x + 146, y + 58), (x + 122, y + 30), (x + 134, y + 30)], GOLD)
    rect(x, y + h - 10, w, 10, (52, 110, 158))

def scene_clinic(x, y, w, h):  # 12 clinic + red cross
    rect(x, y, w, h, (210, 224, 220))
    rect(x + 16, y + 22, w - 32, h - 34, WHITE)
    rect(x + 16, y + 22, w - 32, 8, NAVY)
    rect(x + w // 2 - 16, y + 40, 32, 32, RED)
    rect(x + w // 2 - 6, y + 34, 12, 44, RED)
    rect(x + w // 2 - 16, y + 44, 32, 12, RED)
    rect(x + 26, y + h - 22, 14, 12, SKY)
    rect(x + w - 44, y + h - 22, 14, 12, SKY)
    rect(x, y + h - 8, w, 8, (140, 150, 130))

def scene_church(x, y, w, h):  # 13 church + flames
    rect(x, y, w, h, (30, 32, 44))
    rect(x + 26, y + 30, w - 52, h - 40, (210, 198, 170))
    poly([(x + 26, y + 30), (x + w // 2, y + 8), (x + w - 26, y + 30)], (160, 48, 40))
    rect(x + w // 2 - 3, y - 2, 6, 14, GOLD)
    line(x + w // 2 - 8, y + 2, x + w // 2 + 8, y + 2, GOLD, 2)
    rect(x + w // 2 - 9, y + h - 30, 18, 20, (90, 60, 40))
    for i, (fx, fy, fs) in enumerate(((x + 34, y + 44, 10), (x + w - 46, y + 50, 12),
                                      (x + w // 2 - 6, y + 38, 12))):
        poly([(fx, fy + fs), (fx + fs // 2, fy), (fx + fs, fy + fs)], ORANGE if i % 2 else GOLD)
    rect(x, y + h - 8, w, 8, DARK)

SCENES = [scene_train, scene_un, scene_kyiv, scene_boat, scene_sat,
          scene_capitol, scene_border, scene_parl, scene_chess, scene_bus,
          scene_storm, scene_clinic, scene_church]

def render_scene(fn, x, y, w, h):
    # Draw a scene at a fixed design size, then nearest-neighbour scale-blit
    # it into the target box, so scenes never overflow their card.
    global fb, W, H
    DW, DH = 300, 90
    old_fb, old_W, old_H = fb, W, H
    fb = bytearray(DW * DH * 3)
    W, H = DW, DH
    for i in range(0, DW * DH * 3, 3):
        fb[i], fb[i+1], fb[i+2] = PAPER
    fn(0, 0, DW, DH)
    tmp = fb
    fb, W, H = old_fb, old_W, old_H
    for yy in range(h):
        sy = yy * DH // h
        row = (sy * DW) * 3
        for xx in range(w):
            sx = xx * DW // w
            j = row + sx * 3
            px(x + xx, y + yy, (tmp[j], tmp[j+1], tmp[j+2]))

# ---- data (all 48 stories, Thu 3 Dec 2026) -------------------------------
HERO = [
    dict(n=1, tag="EAST ASIA · CHINA — DIPLOMACY", st="CONFIRMED", src="BBC",
         head="Kim ends Beijing visit, heads home",
         deck="First state visit since 1982 ends in talks."),
    dict(n=2, tag="MIDDLE EAST · LEBANON — LAW", st="OFFICIAL", src="UN / OHCHR",
         head="UN: Israel war crimes in Lebanon",
         deck="UN: war crimes by Israel; Hezbollah attacks too."),
    dict(n=3, tag="EUROPE · UKRAINE — WAR", st="CONFIRMED", src="Reuters",
         head="Kyiv hit again: 17 dead across Ukraine",
         deck="8 dead in Kyiv, 6 at a Kharkiv bus station."),
]
GRID = [
    dict(n=4, tag="AFRICA · MIGRATION", st="REPORTED", src="BBC",
         head="Mauritania boat toll: 224",
         deck="171 of 395 survived."),
    dict(n=5, tag="MIDDLE EAST · IRAN", st="REPORTED", src="Washington Post",
         head="Iran used Starlink vs US",
         deck="SpaceX satellites used."),
    dict(n=6, tag="N. AMERICA · U.S.", st="CONFIRMED", src="AP",
         head="Epstein bill goes to Trump",
         deck="Unanimous; House voted 419-4."),
    dict(n=7, tag="EUROPE · ESTONIA", st="CONFIRMED", src="AP",
         head="Estonia shuts Russia border",
         deck="Shut over sabotage plots."),
    dict(n=8, tag="SOUTH ASIA · INDIA", st="CONFIRMED", src="The Hindu",
         head="Rajya Sabha votes today",
         deck="Lok Sabha passed it 363-166."),
    dict(n=9, tag="EUROPE · CHESS", st="CONFIRMED", src="Chess.com",
         head="Gukesh must win Game 8",
         deck="Sindarov leads 4.5-2.5."),
    dict(n=10, tag="SE ASIA · MYANMAR", st="CONFIRMED", src="AP",
         head="Myanmar bus crash kills 24",
         deck="Students, staff among dead."),
    dict(n=11, tag="N. AMERICA · U.S.", st="CONFIRMED", src="NWS",
         head="Storm threatens S. California",
         deck="Heavy rain, flooding feared."),
    dict(n=12, tag="MIDDLE EAST · GAZA", st="CONFIRMED", src="MSF",
         head="Two MSF staff killed in Gaza",
         deck="Israeli strike hits clinic."),
    dict(n=13, tag="MIDDLE EAST · WEST BANK", st="REPORTED", src="AP",
         head="Settlers torch two churches",
         deck="Extremists attack churches."),
]
NUMBERS = [
    ("850", "India's new parliament"),
    ("363", "votes to pass the bills"),
    ("224", "dead as boat toll rises"),
    ("24", "Myanmar bus crash dead"),
    ("$96", "Brent crude after Hormuz"),
    ("97.7%", "Bougainville 'no' voters"),
]
TIMELINE = [
    ("OVERNIGHT", "Kim ends Beijing visit"),
    ("MORNING", "UN: war crimes in Lebanon"),
    ("MIDDAY", "Kyiv hit, 17 dead"),
    ("AFTERNOON", "Epstein bill to Trump"),
    ("EVENING", "Estonia border shut"),
    ("TONIGHT", "Gukesh Game 8 today"),
]
ALSO = [
    (14, "China tested space weapon in orbit", "Pentagon"),
    (15, "Kharkiv bus station strike kills six", "BBC"),
    (16, "EU boards shadow-fleet tanker", "Reuters"),
    (17, "Bougainville rejects PNG 'no' vote", "AP"),
    (18, "DR Congo halts cobalt exports", "Reuters"),
    (19, "NASA grows fruit in space chambers", "NASA"),
    (20, "Dire-wolf pups join pack of five", "Colossal"),
    (21, "Uganda mourns singer Jose Chameleone, 47", "BBC"),
    (22, "India-NZ Test drawn; Rahul top player", "ESPN"),
    (23, "South Africa beat Bangladesh", "ESPN"),
    (24, "Four Indian boxers in World Cup finals", "TOI"),
    (25, "Rupee falls to near-two-week low", "Reuters"),
    (26, "RBI policy decision in focus", "Reuters"),
    (27, "Gold in focus ahead of Fed meeting", "Reuters"),
    (28, "Australia GDP slows to 1.9%", "The West"),
    (29, "UK Parliament bans smart glasses", "BBC"),
    (30, "Judge halts Nidal Hasan execution", "AP"),
    (31, "Tribunal rejects Argentina oil bid", "Reuters"),
    (32, "Rubio warns war may spread", "AP"),
    (33, "NATO aid to Ukraine totals \u20ac67bn", "NATO"),
    (34, "Gazprom raises gas shipments", "Reuters"),
    (35, "CAA finds fault behind US air chaos", "FAA"),
    (36, "Tusk accuses predecessors of Pegasus tap", "AP"),
    (37, "African nations seek stake in De Beers", "Reuters"),
    (38, "Russia aims back to the Moon", "TASS"),
    (39, "AAP MLAs quit, join BJP before 2027", "TOI"),
    (40, "122 bodies found in Cape Town probe", "BBC"),
    (41, "France urges stronger NATO support", "Reuters"),
    (42, "Kin of slain Filipinos watch Duterte trial", "AP"),
    (43, "Pantone's 2027 Colour: 'Aqua Splash'", "Pantone"),
    (44, "Sinner knee surgery; Aus Open in doubt", "AP"),
    (45, "Wrapped 2026: Bad Bunny tops world", "Spotify"),
    (46, "UN ends support for deported migrants", "UN"),
    (47, "Lebanon arrests ex-official in Tice case", "AP"),
    (48, "Rain alert Tamil Nadu, fog chokes Delhi", "IMD"),
]
DATECHECK = ("Buffett died 1 Dec · Caine died 1 Dec · Alaska 7.5 quake 29 Nov · "
             "Mexico 6.8 quake 30 Nov · Kim arrived in Beijing 1 Dec · "
             "Gukesh–Sindarov Game 7 played 2 Dec · Spain's right wins 29 Nov · "
             "India GDP 7.9% 30 Nov · MLB lockout 2 Dec · Fed decides 9 Dec — NOT YET · "
             "RBI decides 4 Dec — NOT YET")
LEGEND = ("HOW SURE:  OFFICIAL = an authority's word  ·  CONFIRMED = two or more outlets  ·  "
          "REPORTED = one outlet  ·  CLAIM = one side's word, unverified")
FOOTER = ("Every story here happened or was first reported on Thursday 3 December 2026; "
          "disputed claims are attributed. Scenes are drawn, not photographs. "
          "Sources: AP, BBC, Reuters, UN/OHCHR, IOM, NASA, NWS, Chess.com, FIDE.")

STATUS_COL = {"CONFIRMED": GREEN, "REPORTED": AMBER, "OFFICIAL": BLUE, "CLAIM": RED}

def status_badge(x, y, st):
    return badge(x, y, st, STATUS_COL[st])

# ---- sections -------------------------------------------------------------
MX = 24          # side margin
CW = W - 2 * MX  # content width

def masthead(y):
    hline(0, y + 27, W, INK)
    draw_text(MX, y + 8, "THE WORLD IN ONE DAY", 2, INK)
    draw_text(W - MX, y + 8, "48 STORIES · 10 REGIONS · 13 DRAWN SCENES · ALL THU 3 DEC 2026",
              1, NAVY, "r")
    return y + 28

def title_block(y):
    draw_text(MX, y + 6, "Thursday 3 December 2026", 5, INK)
    draw_text(MX, y + 48, "Kim ends Beijing visit · Kyiv counts its dead · UN charges war crimes in Lebanon",
              2, RED)
    hline(MX, y + 72, CW, INK)
    return y + 76

def timeline(y):
    seg = CW // 6
    for i, (lab, txt) in enumerate(TIMELINE):
        x = MX + i * seg
        rect(x, y + 2, 3, 28, RED if i % 2 == 0 else NAVY)
        draw_text(x + 8, y + 2, lab, 1, RED)
        for ln in wrap(txt, 1, seg - 12):
            draw_text(x + 8, y + 12, ln, 1, INK)
            y += 0
    hline(MX, y + 30, CW, INK)
    return y + 32

def hero_card(x, y, w, h, s):
    rect(x, y, w, h, WHITE)
    rect(x, y, w, 2, RED)
    render_scene(SCENES[s["n"] - 1], x + 6, y + 6, w - 12, 84)
    by = y + 96
    circle(x + 16, by + 6, 10, RED)
    draw_text(x + 16, by + 1, str(s["n"]), 1, WHITE, "c")
    draw_text(x + 32, by + 1, s["tag"], 1, RED)
    status_badge(x + w - 92, by, s["st"])
    hy = by + 16
    hy = draw_lines(x + 6, hy, wrap(s["head"], 3, w - 12)[:3], 3, INK, 23)
    hy = draw_lines(x + 6, hy + 2, wrap(s["deck"], 2, w - 12)[:2], 2, (60, 58, 52), 16)
    draw_text(x + 6, y + h - 14, "Source: " + s["src"], 1, GREY)
    return y + h

def hero_row(y):
    h = 232
    cw = (CW - 2 * 12) // 3
    for i, s in enumerate(HERO):
        hero_card(MX + i * (cw + 12), y, cw, h, s)
    return y + h + 6

def numbers_panel(y):
    rect(MX, y, CW, 48, NAVY)
    draw_text(MX + 10, y + 4, "THE DAY IN NUMBERS", 1, GOLD)
    seg = CW // 6
    for i, (num, lab) in enumerate(NUMBERS):
        x = MX + i * seg
        draw_text(x + 10, y + 14, num, 3, WHITE)
        draw_text(x + 10, y + 37, lab, 1, (200, 210, 225))
    return y + 48 + 6

def grid_card(x, y, w, h, s):
    rect(x, y, w, h, WHITE)
    render_scene(SCENES[s["n"] - 1], x + 4, y + 4, w - 8, 40)
    circle(x + 14, y + 50, 8, NAVY)
    draw_text(x + 14, y + 46, str(s["n"]), 1, WHITE, "c")
    draw_text(x + 26, y + 46, s["tag"], 1, RED)
    hy = y + 60
    hy = draw_lines(x + 4, hy, wrap(s["head"], 2, w - 8)[:2], 2, INK, 15)
    hy = draw_lines(x + 4, hy + 1, wrap(s["deck"], 1, w - 8)[:1], 1, (60, 58, 52), 9)
    draw_text(x + 4, y + h - 12, s["src"], 1, GREY)
    status_badge(x + w - 72, y + h - 13, s["st"])
    return y + h

def grid(y):
    h = 116
    cw = (CW - 4 * 10) // 5
    for r in range(2):
        for c in range(5):
            grid_card(MX + c * (cw + 10), y + r * (h + 8), cw, h, GRID[r * 5 + c])
    return y + 2 * h + 8

def world_map(y):
    h = 88
    rect(MX, y, CW, h, SEA)
    draw_text(MX + 6, y + 4, "WHERE IT HAPPENED", 2, WHITE)
    draw_text(MX + 6, y + 22, "1-13: the drawn stories", 1, WHITE)
    # rough continents (flat green blobs on the blue sea)
    poly([(MX+30, y+38), (MX+90, y+22), (MX+150, y+30), (MX+170, y+48),
          (MX+120, y+62), (MX+60, y+58)], LAND)                    # N America
    poly([(MX+150, y+66), (MX+185, y+64), (MX+195, y+80), (MX+160, y+86),
          (MX+140, y+76)], LAND)                                    # S America
    poly([(MX+440, y+24), (MX+520, y+14), (MX+560, y+28), (MX+540, y+52),
          (MX+480, y+56), (MX+445, y+42)], LAND)                    # Europe
    poly([(MX+430, y+58), (MX+500, y+54), (MX+530, y+68), (MX+500, y+84),
          (MX+450, y+82)], LAND)                                    # Africa
    poly([(MX+560, y+18), (MX+760, y+10), (MX+880, y+26), (MX+900, y+52),
          (MX+800, y+66), (MX+700, y+60), (MX+600, y+48), (MX+560, y+36)], LAND)  # Asia
    poly([(MX+820, y+70), (MX+880, y+68), (MX+900, y+80), (MX+850, y+86),
          (MX+820, y+82)], LAND)                                    # Australia
    pins = [(1, 826, 27), (2, 580, 36), (3, 582, 16), (4, 468, 37),
            (5, 655, 24), (6, 303, 27), (7, 558, 8), (8, 721, 33),
            (9, 512, 21), (10, 772, 37), (11, 150, 36), (12, 604, 44),
            (13, 624, 34)]
    for n, px_, py_ in pins:
        circle(MX + px_, y + py_, 9, RED)
        draw_text(MX + px_, y + py_ - 4, str(n), 1, WHITE, "c")
    draw_text(MX + 440, y + 16, "LONDON", 1, INK)
    return y + h + 6

def also_list(y):
    draw_text(MX, y, "ALSO ON THURSDAY 3 DECEMBER — 35 MORE STORIES", 2, INK)
    y += 20
    colw = (CW - 2 * 14) // 3
    bottom = y
    for col in range(3):
        cx = MX + col * (colw + 14)
        cy = y
        for n, head, src in ALSO[col * 12:(col + 1) * 12]:
            s = "%d. %s — %s" % (n, head, src)
            lines = wrap(s, 1, colw)
            for ln in lines[:2]:
                draw_text(cx, cy, ln, 1, INK)
                cy += 10
        bottom = max(bottom, cy)
    return bottom + 4

def date_check(y):
    lines = wrap("DATE CHECK — LEFT OUT ON PURPOSE:  " + DATECHECK, 1, CW - 16)
    h = len(lines) * 11 + 10
    rect(MX, y, CW, h, RED)
    yy = y + 5
    for ln in lines:
        draw_text(MX + 8, yy, ln, 1, WHITE)
        yy += 11
    return y + h + 6

def legend_footer(y):
    y = draw_lines(MX, y, wrap(LEGEND, 1, CW), 1, INK, 10)
    hline(MX, y + 2, CW, INK)
    y = draw_lines(MX, y + 6, wrap(FOOTER, 1, CW), 1, GREY, 10)
    return y

def main():
    y = 0
    y = masthead(y)
    y = title_block(y)
    y = timeline(y)
    y = hero_row(y)
    y = numbers_panel(y)
    y = grid(y)
    y = world_map(y)
    y = also_list(y)
    y = date_check(y)
    y = legend_footer(y)
    print("final y =", y, "canvas H =", H)
    save_png(os.path.join(OUT, "entry.png"))

if __name__ == "__main__":
    main()
