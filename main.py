#!/usr/bin/env python3
"""Draw a one-page world-news front page for Saturday 28 November 2026.

Pure standard library: the picture is painted pixel by pixel into an RGB
buffer and encoded as a PNG with zlib and struct. No network, no clock,
no randomness, so two runs write byte-identical output.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (247, 242, 230)
INK = (22, 22, 26)
RED = (178, 32, 44)
BLUE = (29, 78, 137)
TEAL = (16, 122, 110)
AMBER = (196, 120, 18)
PURPLE = (96, 62, 140)
GREEN = (46, 110, 52)
GREY = (84, 84, 90)
LIGHT = (255, 255, 255)
SKY = (198, 222, 240)
SAND = (238, 220, 178)

# A 5x7 bitmap font drawn for this entry. Each glyph is seven rows of
# five pixels; '#' marks a filled pixel.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "%": ["##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "(": ["...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"],
    ")": ["##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
}


class Canvas:
    """A tiny RGB raster with the few shapes this page needs."""

    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(bytes(colour) * (width * height))

    def set_pixel(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            offset = (y * self.width + x) * 3
            self.pixels[offset:offset + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        for row in range(y, y + h):
            if 0 <= row < self.height:
                start = max(x, 0)
                end = min(x + w, self.width)
                if end > start:
                    offset = (row * self.width + start) * 3
                    self.pixels[offset:offset + (end - start) * 3] = (
                        bytes(colour) * (end - start))

    def frame(self, x, y, w, h, colour, weight=3):
        self.rect(x, y, w, weight, colour)
        self.rect(x, y + h - weight, w, weight, colour)
        self.rect(x, y, weight, h, colour)
        self.rect(x + w - weight, y, weight, h, colour)

    def line(self, x0, y0, x1, y1, colour, weight=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            x = x0 + (x1 - x0) * i // steps
            y = y0 + (y1 - y0) * i // steps
            self.rect(x - weight // 2, y - weight // 2, weight, weight, colour)

    def disc(self, cx, cy, radius, colour):
        for y in range(cy - radius, cy + radius + 1):
            for x in range(cx - radius, cx + radius + 1):
                if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= radius * radius:
                    self.set_pixel(x, y, colour)

    def ring(self, cx, cy, radius, colour, weight=4):
        for y in range(cy - radius - weight, cy + radius + weight + 1):
            for x in range(cx - radius - weight, cx + radius + weight + 1):
                dist = (x - cx) * (x - cx) + (y - cy) * (y - cy)
                if radius * radius <= dist <= (radius + weight) ** 2:
                    self.set_pixel(x, y, colour)

    def triangle(self, x0, y0, x1, y1, x2, y2, colour):
        top = min(y0, y1, y2)
        bottom = max(y0, y1, y2)
        for y in range(top, bottom + 1):
            xs = []
            for ax, ay, bx, by in ((x0, y0, x1, y1), (x1, y1, x2, y2),
                                   (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= y <= max(ay, by):
                    xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
            if len(xs) >= 2:
                self.rect(int(min(xs)), y, int(max(xs) - min(xs)) + 1, 1, colour)

    def text(self, x, y, words, scale, colour):
        cursor = x
        for ch in words.upper():
            glyph = FONT.get(ch, FONT["?"])
            for row, line in enumerate(glyph):
                for col, mark in enumerate(line):
                    if mark == "#":
                        self.rect(cursor + col * scale, y + row * scale,
                                  scale, scale, colour)
            cursor += 6 * scale
        return cursor - x

    def text_width(self, words, scale):
        return len(words) * 6 * scale - scale

    def centred(self, y, words, scale, colour):
        width = self.text_width(words, scale)
        self.text((self.width - width) // 2, y, words, scale, colour)

    def wrapped(self, x, y, words, scale, colour, max_width, leading=None):
        if leading is None:
            leading = 9 * scale
        lines = []
        current = ""
        for word in words.upper().split():
            trial = word if not current else current + " " + word
            if self.text_width(trial, scale) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        for i, line in enumerate(lines):
            self.text(x, y + i * leading, line, scale, colour)
        return y + len(lines) * leading


def draw_school_blast(page, x, y):
    """A schoolhouse under a burst: the Kunar lead picture."""
    page.rect(x, y + 58, 150, 66, LIGHT)
    page.frame(x, y + 58, 150, 66, INK, 4)
    page.triangle(x - 8, y + 60, x + 75, y + 14, x + 158, y + 60, RED)
    page.rect(x + 62, y + 92, 26, 32, BLUE)
    page.rect(x + 14, y + 74, 24, 18, SKY)
    page.rect(x + 112, y + 74, 24, 18, SKY)
    cx, cy = x + 196, y + 40
    for dx, dy in ((0, -34), (24, -24), (34, 0), (24, 24), (0, 34),
                   (-24, 24), (-34, 0), (-24, -24)):
        page.line(cx, cy, cx + dx, cy + dy, AMBER, 7)
    page.disc(cx, cy, 15, RED)
    page.disc(cx, cy, 7, AMBER)
    page.rect(x - 6, y + 124, 250, 6, INK)


def draw_drone(page, x, y):
    page.line(x + 6, y + 6, x + 54, y + 54, INK, 5)
    page.line(x + 54, y + 6, x + 6, y + 54, INK, 5)
    for cx, cy in ((x + 6, y + 6), (x + 54, y + 6), (x + 6, y + 54),
                   (x + 54, y + 54)):
        page.ring(cx, cy, 8, BLUE, 4)
    page.disc(x + 30, y + 30, 8, RED)


def draw_ship(page, x, y):
    page.triangle(x + 4, y + 38, x + 58, y + 38, x + 48, y + 56, BLUE)
    page.rect(x + 10, y + 38, 42, 6, BLUE)
    page.rect(x + 24, y + 18, 16, 20, INK)
    page.line(x + 32, y + 18, x + 32, y + 4, INK, 4)
    page.rect(x + 32, y + 4, 14, 8, RED)
    page.line(x, y + 62, x + 60, y + 62, TEAL, 5)


def draw_ballot(page, x, y, colour):
    page.rect(x + 6, y + 26, 48, 34, LIGHT)
    page.frame(x + 6, y + 26, 48, 34, INK, 4)
    page.rect(x + 22, y + 4, 16, 24, SAND)
    page.frame(x + 22, y + 4, 16, 24, INK, 3)
    page.line(x + 16, y + 44, x + 26, y + 54, colour, 6)
    page.line(x + 26, y + 54, x + 46, y + 34, colour, 6)


def draw_syringe(page, x, y):
    page.line(x + 10, y + 50, x + 42, y + 18, TEAL, 9)
    page.line(x + 42, y + 18, x + 56, y + 4, INK, 4)
    page.line(x + 4, y + 44, x + 16, y + 56, INK, 5)
    page.disc(x + 48, y + 48, 9, RED)
    page.disc(x + 52, y + 34, 5, AMBER)


def draw_sun(page, x, y):
    page.disc(x + 30, y + 30, 14, AMBER)
    for dx, dy in ((0, -26), (18, -18), (26, 0), (18, 18), (0, 26),
                   (-18, 18), (-26, 0), (-18, -18)):
        page.line(x + 30, y + 30, x + 30 + dx, y + 30 + dy, AMBER, 5)


ICONS = {
    "drone": draw_drone,
    "ship": draw_ship,
    "ballot_blue": lambda p, x, y: draw_ballot(p, x, y, BLUE),
    "ballot_red": lambda p, x, y: draw_ballot(p, x, y, RED),
    "syringe": draw_syringe,
    "sun": draw_sun,
}

PANELS = [
    ("UKRAINE", BLUE, "drone",
     "1,246 drones downed",
     "Russia claim; nine killed in Ukraine"),
    ("GULF OF OMAN", TEAL, "ship",
     "US stops ship at Iran blockade",
     "Pacific Archer disabled; oil $91"),
    ("TAIWAN", PURPLE, "ballot_blue",
     "Taipei held in local vote",
     "Ruling party gains; Chinese jets circle"),
    ("SPAIN", RED, "ballot_red",
     "Snap election Sunday",
     "Right leads polls; 14 die on migrant boat"),
    ("UGANDA", GREEN, "syringe",
     "First mRNA Ebola trial",
     "Bundibugyo vaccine test begins"),
    ("AUSTRALIA", AMBER, "sun",
     "Labor loses Victoria",
     "12 years end; Jess Wilson to lead"),
]


def panel(page, x, y, w, h, kicker, colour, icon, headline, sub):
    page.rect(x, y, w, h, LIGHT)
    page.frame(x, y, w, h, INK, 3)
    page.rect(x, y, w, 30, colour)
    page.text(x + 12, y + 6, kicker, 3, LIGHT)
    ICONS[icon](page, x + 12, y + 48)
    text_x = x + 88
    text_w = w - 100
    after = page.wrapped(text_x, y + 42, headline, 4, INK, text_w, 36)
    page.wrapped(text_x, after + 2, sub, 3, GREY, text_w, 24)


def build_page():
    page = Canvas(WIDTH, HEIGHT, PAPER)

    # Masthead: the day is named in the largest type on the page.
    page.rect(0, 0, WIDTH, 14, RED)
    page.centred(26, "WORLD NEWS IN ONE DAY", 6, INK)
    page.centred(78, "SATURDAY 28 NOVEMBER 2026", 5, RED)
    page.rect(24, 132, WIDTH - 48, 4, INK)
    page.rect(24, 142, WIDTH - 48, 2, INK)

    # Lead story.
    lead_y = 156
    page.rect(24, lead_y, WIDTH - 48, 210, LIGHT)
    page.frame(24, lead_y, WIDTH - 48, 210, INK, 4)
    page.rect(24, lead_y, WIDTH - 48, 34, RED)
    page.text(40, lead_y + 7, "AFGHANISTAN - LEAD STORY", 3, LIGHT)
    draw_school_blast(page, 56, lead_y + 56)
    after = page.wrapped(336, lead_y + 46, "Blast beside school kills students",
                         5, INK, 640, 46)
    page.wrapped(336, after + 4,
                 "Asadabad, Kunar: 10 dead, 110 hurt. Mining depot blamed.",
                 3, GREY, 640, 26)

    # Six panels in two columns.
    grid_y = 376
    col_w = 482
    row_h = 172
    for i, (kicker, colour, icon, headline, sub) in enumerate(PANELS):
        col = i % 2
        row = i // 2
        x = 24 + col * (col_w + 12)
        y = grid_y + row * (row_h + 8)
        panel(page, x, y, col_w, row_h, kicker, colour, icon, headline, sub)

    # Footer strip with three more of the day's stories.
    foot_y = 914
    page.rect(24, foot_y, WIDTH - 48, 86, INK)
    page.text(40, foot_y + 10, "ALSO TODAY", 3, AMBER)
    page.wrapped(40, foot_y + 34,
                 "Myanmar wedding strike kills about 20 - Gaza aid "
                 "guards killed - El Nino floods Peru and Ecuador",
                 3, LIGHT, WIDTH - 80, 25)
    return page


def encode_png(page):
    raw = bytearray()
    stride = page.width * 3
    for y in range(page.height):
        raw.append(0)
        raw.extend(page.pixels[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", page.width, page.height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    data = encode_png(build_page())
    target = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        target = os.path.join(os.getcwd(), "output", "entry.png")
        os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(data)


if __name__ == "__main__":
    main()
