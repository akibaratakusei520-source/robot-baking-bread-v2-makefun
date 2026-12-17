"""Tiny flour-dusted robot proudly holding a lopsided sourdough loaf.

Pure-stdlib 1024x1024 PNG renderer: scanline shapes on an RGB buffer.
"""
import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bytes(bg) * W * H)

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(H, y1)):
            for x in range(max(0, x0), min(W, x1)):
                self.set(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            for x in range(int(cx - dx), int(cx + dx) + 1):
                self.set(x, y, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def line(self, x0, y0, x1, y1, c, w=6):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.circle(int(x), int(y), w // 2, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(int(a), int(b) + 1):
                    self.set(x, y, c)

    def save(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 6))
               + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)


def draw():
    c = Canvas((252, 238, 214))                     # warm kitchen wall
    c.rect(0, 790, W, H, (196, 138, 92))            # counter / floor
    c.rect(0, 790, W, 812, (164, 108, 66))
    c.ellipse(512, 880, 360, 60, (176, 118, 74))    # soft shadow
    # window glow + hanging pans for kitchen context
    c.rect(70, 80, 330, 360, (255, 248, 220))
    c.rect(70, 80, 330, 360, (255, 248, 220))
    for x in (760, 870):
        c.line(x, 60, x, 150, (90, 90, 100), 8)
        c.circle(x, 205, 58, (120, 128, 140))
        c.circle(x, 205, 44, (150, 158, 170))
    # robot legs and feet
    c.rect(430, 700, 480, 800, (96, 110, 128))
    c.rect(545, 700, 595, 800, (96, 110, 128))
    c.ellipse(450, 812, 62, 24, (60, 70, 88))
    c.ellipse(575, 812, 62, 24, (60, 70, 88))
    # round body, apron
    c.ellipse(512, 590, 185, 165, (168, 196, 214))
    c.ellipse(512, 590, 185, 165, (168, 196, 214))
    c.poly([(420, 500), (604, 500), (650, 730), (374, 730)], (255, 252, 244))
    c.line(420, 500, 604, 500, (220, 90, 90), 10)
    # head: dome, ears, antenna with chef hat
    c.circle(512, 330, 150, (196, 220, 234))
    c.circle(362, 330, 34, (120, 150, 176))
    c.circle(662, 330, 34, (120, 150, 176))
    c.line(512, 185, 512, 120, (96, 110, 128), 10)
    c.circle(512, 108, 20, (232, 84, 84))
    for cx, cy, r in ((430, 205, 62), (512, 175, 76), (594, 205, 62)):
        c.circle(cx, cy, r, (255, 255, 252))
    c.rect(418, 205, 606, 248, (255, 255, 252))
    # face: big proud eyes, rosy cheeks, open smile
    c.ellipse(512, 350, 118, 96, (38, 48, 66))
    c.circle(468, 335, 30, (255, 255, 255))
    c.circle(556, 335, 30, (255, 255, 255))
    c.circle(472, 340, 15, (30, 34, 48))
    c.circle(552, 340, 15, (30, 34, 48))
    c.circle(478, 333, 6, (255, 255, 255))
    c.circle(558, 333, 6, (255, 255, 255))
    c.ellipse(512, 398, 34, 24, (255, 170, 150))
    c.ellipse(512, 392, 34, 20, (38, 48, 66))
    c.ellipse(420, 392, 30, 18, (250, 160, 160))
    c.ellipse(604, 392, 30, 18, (250, 160, 160))
    # arms raised holding the loaf overhead-forward
    c.line(365, 560, 300, 560, (120, 150, 176), 42)
    c.line(659, 560, 724, 560, (120, 150, 176), 42)
    c.circle(296, 562, 36, (196, 220, 234))
    c.circle(728, 562, 36, (196, 220, 234))
    # hilariously lopsided sourdough: big left bulge, droopy right tip
    c.ellipse(470, 545, 235, 105, (198, 128, 62))
    c.ellipse(690, 580, 110, 66, (186, 114, 52))
    c.ellipse(400, 512, 150, 70, (222, 156, 84))
    for x, y in ((350, 500), (460, 482), (565, 502)):
        c.line(x - 42, y + 22, x + 42, y - 22, (250, 224, 178), 16)
    # flour dusting: white blobs on hat, face edge, apron, loaf, air
    for cx, cy, r in ((455, 180, 26), (560, 150, 20), (512, 640, 34),
                      (440, 690, 24), (590, 680, 22), (330, 430, 20),
                      (250, 300, 14), (790, 330, 16), (700, 250, 12),
                      (300, 620, 16), (740, 620, 18)):
        c.circle(cx, cy, r, (255, 255, 250))
    return c


def main():
    os.makedirs("/output", exist_ok=True)
    draw().save("/output/entry.png")


if __name__ == "__main__":
    main()
