#!/usr/bin/env python3
"""The World Today - Friday 27 November 2026.

Draws a one-page newspaper image summing up the world news of
Friday 27 November 2026 (UTC): 40 sourced stories in 8 sections,
a UTC timeline band and a code-drawn world map with story markers.

Standard library only (Pillow is NOT used - this is pure stdlib:
zlib + struct write the PNG by hand). Deterministic: two runs
produce byte-identical output.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- colours
PAPER = (253, 253, 248)
INK = (18, 18, 18)
NAVY = (13, 33, 62)
NAVY_LT = (27, 58, 102)
GOLD = (197, 148, 44)
SKY = (222, 235, 245)
SEA = (186, 214, 235)
LAND = (196, 205, 178)
LAND_EDGE = (120, 130, 105)
RED = (178, 34, 34)
GREY = (90, 90, 90)
RULE = (180, 180, 170)
SECTION_BG = (255, 255, 255)
HEAD_BG = (13, 33, 62)

# ---------------------------------------------------------------- fonts
# DejaVu is the standard font shipped with the base system image.
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")

# ---------------------------------------------------------------- stories
# (headline, detail, outlet) -- every story first reported 27 Nov 2026 (UTC)
SECTIONS = [
    ("AMERICAS", [
        ("Thanksgiving storm leaves 900,000 in dark",
         "Power out across US East Coast; floods hit Virginia, New Jersey", "AP"),
        ("Macy's parade postponed for first time",
         "100th parade moves to Saturday as storm winds hit New York", "NPR"),
        ("Black Friday shoppers chase record spend",
         "183m expected; AI tools guide buyers as costs bite", "AP"),
        ("Zelensky hits out at Trump-Putin friendship",
         "Kyiv: US 'too focused on Middle East', not pressing Moscow", "BBC"),
        ("Trump tells Putin to 'pull back' in Europe",
         "US president urges an end to military aggression", "Reuters"),
    ]),
    ("EUROPE", [
        ("EU summit fails on budget and Ukraine loan",
         "EUR 45bn loan for 2027 stalls after 12 hours of talks", "AP"),
        ("Russia passes record defence budget",
         "$609bn approved as military spending surges", "Reuters"),
        ("Russia fires 155 drones at Ukraine overnight",
         "110 downed; one killed in Zaporizhzhia, Kyiv says", "Kyiv Post"),
        ("Ukraine downs drone with laser, first time",
         "Kyiv claims first laser kill of a jet-powered drone", "Reuters"),
        ("Spain's election campaign ends in rallies",
         "Sanchez defies polls ahead of Sunday's snap vote", "BBC"),
    ]),
    ("MIDDLE EAST", [
        ("Houthis hit Saudi Aramco refinery",
         "One Nepali worker killed in Jazan; some output halted", "Reuters"),
        ("Tanker hit by mine in Strait of Hormuz",
         "IRGC reports blast as shipping fears lift oil prices", "Al Jazeera"),
        ("Iran calls Kuwait drone deaths 'suspicious'",
         "Two Italians killed by debris; Tehran denies role", "Al Jazeera"),
        ("Israeli strikes kill 10 in Gaza",
         "Senior Hamas official among dead, hospitals say", "AP"),
        ("Erdogan ratifies Mecca defence pact",
         "Turkiye joins Saudi-Pakistan alliance amid attacks", "Al Jazeera"),
    ]),
    ("ASIA-PACIFIC", [
        ("NZ coalition falls one seat short",
         "Final count leaves Luxon seeking a deal to stay in power", "BBC"),
        ("India frees 164 trafficked cyber-fraud victims",
         "Police bust network luring foreigners to scam centres", "Reuters"),
        ("China sets 5-year defence education plan",
         "Lessons to reach schools and gig workers by 2030", "AP"),
        ("Taiwan votes in local polls on Saturday",
         "Test for Lai's DPP ahead of 2028 presidential race", "AP"),
        ("Duterte on trial at ICC in The Hague",
         "Ex-Philippine president faces drug-war charges", "BBC"),
    ]),
    ("AFRICA", [
        ("Kenya cult leader guilty over 123 more deaths",
         "Mackenzie convicted weeks after child-murder sentence", "BBC"),
        ("Johannesburg elects Mashaba as mayor",
         "ANC-backed deal keeps party influence in hub", "Reuters"),
        ("Congo Ebola cases pass 12,000",
         "5,904 dead; fighting in Ituri hampers responders", "AP"),
        ("Zambia holds key rate at 10.75%",
         "Inflation 6.4%, inside the 6-8% target band", "Reuters"),
        ("Uganda pulls troops from Congo town",
         "Withdrawal follows a diplomatic row, BBC reports", "BBC"),
    ]),
    ("BUSINESS", [
        ("Binance completes recovery after $6.3bn heist",
         "Exchange says withdrawal work done after crypto theft", "Reuters"),
        ("US trade deficit widens to $149.5bn",
         "Fourth straight monthly rise in the goods gap", "Reuters"),
        ("Stocks jump to best week in over a year",
         "S&P 500 up 1.6% on Friday; Nasdaq gains 2.3%", "AP"),
        ("Oil nears $98 on Hormuz and Saudi fears",
         "Brent heads for first weekly gain in four weeks", "Reuters"),
        ("Fashion brands shift orders from Bangladesh",
         "Zara, H&M move $254m amid unrest; India gains", "Reuters"),
    ]),
    ("TECH & SCIENCE", [
        ("US Air Force cloud platform hacked",
         "Intruders breach the flagship Cloud One system", "Reuters"),
        ("Banned Nvidia chips found at China site",
         "Blackwell tech installed in Shanghai, reports say", "Reuters"),
        ("SpaceX wins nod for 1m data satellites",
         "Musk plan for orbital data centres approved", "BBC"),
        ("FIFA hit by cyberattack, data stolen",
         "Personal and business information accessed", "Reuters"),
        ("New data maps sinking African cities",
         "Satellites show how fast coastal cities subside", "BBC"),
    ]),
    ("SPORT", [
        ("England lead T20 series 2-1 in Australia",
         "Overton takes five as tourists win rain-hit Gabba game", "Reuters"),
        ("Forest beat Chelsea 3-2 at City Ground",
         "Gibbs-White scores twice; first home win since 1997", "BBC"),
        ("Antonelli fastest in Qatar GP practice",
         "Mercedes rookie tops Russell at Lusail", "BBC"),
        ("Gukesh and Sindarov draw game three",
         "World title match level at 1.5-1.5 in Geneva", "Reuters"),
        ("France face Springboks in Nations final",
         "First champions crowned at Twickenham on Sunday", "Reuters"),
    ]),
]

TIMELINE = [
    ("04:40", "Bahrain condemns Houthi attacks"),
    ("09:37", "Zambia holds its key rate at 10.75%"),
    ("17:19", "Kenya cult chief guilty of 123 deaths"),
    ("18:00", "Zelensky hits out at Trump-Putin ties"),
    ("20:34", "Capsized Ibiza tanker to be towed off"),
    ("21:55", "Spain's final rallies before vote"),
]

# Rough continent outlines (lon, lat), drawn fresh for this image.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 72), (-65, 60), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
     (-85, 30), (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40),
     (-125, 48), (-140, 60), (-165, 60)],
    # South America
    [(-80, 10), (-75, 11), (-60, 9), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -41), (-70, -54), (-73, -37),
     (-70, -18), (-80, -5), (-81, 5)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (30, 70), (20, 70),
     (12, 65), (5, 58), (0, 50), (-5, 44), (-9, 38)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (40, 15), (43, 11),
     (48, 11), (51, 10), (44, 0), (40, -10), (35, -18), (32, -26),
     (26, -34), (19, -35), (15, -27), (12, -18), (9, -1), (4, 6), (-8, 5),
     (-13, 8), (-17, 15), (-17, 21), (-15, 27), (-10, 31)],
    # Asia
    [(30, 70), (40, 68), (60, 69), (75, 73), (90, 75), (110, 76),
     (130, 72), (160, 70), (170, 66), (162, 60), (158, 52), (142, 50),
     (140, 40), (135, 35), (129, 33), (127, 38), (122, 39), (120, 32),
     (110, 20), (105, 10), (100, 8), (98, 15), (92, 21), (88, 22),
     (80, 13), (75, 8), (72, 20), (66, 25), (60, 25), (52, 27), (48, 30),
     (44, 29), (40, 32), (36, 36), (30, 38), (28, 41), (30, 45),
     (28, 46), (32, 50), (35, 55), (32, 60), (30, 66)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
     (137, -35), (140, -38), (147, -39), (150, -37), (153, -27),
     (146, -19), (142, -11), (136, -12), (132, -11), (126, -14),
     (122, -17), (118, -20)],
]

# (number, lon, lat, label) markers on the map
MARKERS = [
    (1, -74, 41, "New York storm"),
    (2, 30, 50, "Kyiv drones"),
    (3, 4, 51, "Brussels summit"),
    (4, 34, 31, "Gaza strikes"),
    (5, 47, 25, "Riyadh refinery"),
    (6, 57, 27, "Hormuz tanker"),
    (7, 28, -26, "Johannesburg"),
    (8, 175, -41, "Wellington"),
]

SOURCES = "AP, BBC, Reuters, Al Jazeera, NPR, Kyiv Post, Cricinfo"


# ---------------------------------------------------------------- PNG writer
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, rgb):
    """rgb: bytes of W*H*3 pixels, top row first."""
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(raw, 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(H, y1)):
            base = y * W * 3
            for x in range(max(0, x0), min(W, x1)):
                i = base + x * 3
                self.px[i:i + 3] = bytes(c)

    def hline(self, x0, x1, y, c):
        for x in range(max(0, x0), min(W, x1)):
            self.set(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(max(0, y0), min(H, y1)):
            self.set(x, y, c)

    def disc(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, c)

    def ring(self, cx, cy, r, c):
        for a in range(360):
            import math
            x = round(cx + r * math.cos(math.radians(a)))
            y = round(cy + r * math.sin(math.radians(a)))
            self.set(x, y, c)

    def poly(self, pts, c):
        """Scanline fill of a polygon given as [(x, y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(max(0, int(xs[k])), min(W, int(xs[k + 1]) + 1)):
                    self.set(x, y, c)

    def polyline(self, pts, c):
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1)]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                x = round(x0 + (x1 - x0) * s / steps)
                y = round(y0 + (y1 - y0) * s / steps)
                self.set(x, y, c)


# ---------------------------------------------------------------- text (own TTF rasteriser)
class Font:
    """Minimal TrueType renderer: glyph outlines via fontTools-free parsing.

    We parse the TTF 'glyf' table ourselves (simple glyphs only, with
    composite fallback to the .notdef box) and rasterise with a scanline
    fill. Deterministic across runs on the same font files.
    """

    def __init__(self, path, size):
        self.size = size
        data = open(path, "rb").read()
        self.data = data
        # table directory first: unitsPerEm lives in the 'head' table
        n_tables = struct.unpack(">H", data[4:6])[0]
        self.tables = {}
        for i in range(n_tables):
            off = 12 + i * 16
            tag = data[off:off + 4].decode("latin1")
            toff, tlen = struct.unpack(">II", data[off + 8:off + 16])
            self.tables[tag] = (toff, tlen)
        hoff0, _ = self.tables["head"]
        self.units_per_em = struct.unpack(">H", data[hoff0 + 18:hoff0 + 20])[0]
        self.scale = size / self.units_per_em
        # cmap format 4
        coff, _ = self.tables["cmap"]
        n_sub = struct.unpack(">H", data[coff + 2:coff + 4])[0]
        self.cmap = None
        for i in range(n_sub):
            plat, enc, suboff = struct.unpack(">HHI", data[coff + 4 + i * 8:coff + 12 + i * 8])
            fmt = struct.unpack(">H", data[coff + suboff:coff + suboff + 2])[0]
            if fmt == 4:
                self.cmap = coff + suboff
                break
        # loca / glyf / head / hmtx / maxp
        hoff, _ = self.tables["head"]
        self.index_to_loc_format = struct.unpack(">h", data[hoff + 50:hoff + 52])[0]
        self.loca_off, _ = self.tables["loca"]
        self.glyf_off, _ = self.tables["glyf"]
        self.hmtx_off, _ = self.tables["hmtx"]
        self.num_glyphs = struct.unpack(">H", data[self.tables["maxp"][0] + 4:
                                                   self.tables["maxp"][0] + 6])[0]
        # hhea ascent, so draw() can take the TOP of the em box as y
        hhea_off, _ = self.tables["hhea"]
        self.ascent = struct.unpack(">h", data[hhea_off + 4:hhea_off + 6])[0] * self.scale
        self._glyph_cache = {}

    def _glyph_index(self, ch):
        code = ord(ch)
        if self.cmap is None:
            return 0
        c = self.cmap
        seg_count = struct.unpack(">H", self.data[c + 6:c + 8])[0] // 2
        end_off = c + 14
        start_off = end_off + 2 * seg_count + 2
        delta_off = start_off + 2 * seg_count
        range_off = delta_off + 2 * seg_count
        for i in range(seg_count):
            end = struct.unpack(">H", self.data[end_off + 2 * i:end_off + 2 * i + 2])[0]
            if code <= end:
                start = struct.unpack(">H", self.data[start_off + 2 * i:start_off + 2 * i + 2])[0]
                if code < start:
                    return 0
                delta = struct.unpack(">h", self.data[delta_off + 2 * i:delta_off + 2 * i + 2])[0]
                ro = struct.unpack(">H", self.data[range_off + 2 * i:range_off + 2 * i + 2])[0]
                if ro == 0:
                    return (code + delta) % 65536
                addr = range_off + 2 * i + ro + 2 * (code - start)
                return (struct.unpack(">H", self.data[addr:addr + 2])[0] + delta) % 65536
        return 0

    def _glyph_offset(self, gid):
        if self.index_to_loc_format == 0:
            base = self.loca_off + gid * 2
            a = struct.unpack(">H", self.data[base:base + 2])[0] * 2
            b = struct.unpack(">H", self.data[base + 2:base + 4])[0] * 2
        else:
            base = self.loca_off + gid * 4
            a, b = struct.unpack(">II", self.data[base:base + 8])
        return self.glyf_off + a, self.glyf_off + b

    def _glyph(self, gid):
        """Return (advance_width_px, [(x, y) points of outline contours])."""
        if gid in self._glyph_cache:
            return self._glyph_cache[gid]
        adv = struct.unpack(">H", self.data[self.hmtx_off + gid * 4:
                                            self.hmtx_off + gid * 4 + 2])[0] * self.scale
        start, end = self._glyph_offset(gid)
        if end <= start:
            self._glyph_cache[gid] = (adv, [])
            return adv, []
        n_contours = struct.unpack(">h", self.data[start:start + 2])[0]
        if n_contours < 0:  # composite glyph: fall back to empty (rare for our text)
            self._glyph_cache[gid] = (adv, [])
            return adv, []
        x_min = struct.unpack(">h", self.data[start + 2:start + 4])[0]
        # endPtsOfContours
        ends = [struct.unpack(">H", self.data[start + 10 + 2 * i:start + 12 + 2 * i])[0]
                for i in range(n_contours)]
        n_pts = ends[-1] + 1 if ends else 0
        instr_len = struct.unpack(">H", self.data[start + 10 + 2 * n_contours:
                                                  start + 12 + 2 * n_contours])[0]
        p = start + 12 + 2 * n_contours + instr_len
        flags = []
        while len(flags) < n_pts:
            f = self.data[p]
            p += 1
            flags.append(f)
            if f & 0x08:
                rep = self.data[p]
                p += 1
                flags.extend([f] * rep)
        xs = []
        x = 0
        for f in flags:
            if f & 0x02:
                d = self.data[p]
                p += 1
                x += d if (f & 0x10) else -d
            elif not (f & 0x10):
                x += struct.unpack(">h", self.data[p:p + 2])[0]
                p += 2
            xs.append(x)
        ys = []
        y = 0
        for f in flags:
            if f & 0x04:
                d = self.data[p]
                p += 1
                y += d if (f & 0x20) else -d
            elif not (f & 0x20):
                y += struct.unpack(">h", self.data[p:p + 2])[0]
                p += 2
            ys.append(y)
        contours = []
        s = 0
        for e in ends:
            pts = []
            for i in range(s, e + 1):
                on = bool(flags[i] & 0x01)
                pts.append((xs[i] * self.scale, -ys[i] * self.scale, on))
            contours.append(pts)
            s = e + 1
        result = (adv, contours)
        self._glyph_cache[gid] = result
        return result

    def text_width(self, text):
        w = 0.0
        for ch in text:
            adv, _ = self._glyph(self._glyph_index(ch))
            w += adv
        return w

    def draw(self, cv, x, y, text, color):
        """Draw text with top-left at (x, y); y is the top of the em box."""
        y = y + self.ascent
        cx = float(x)
        for ch in text:
            gid = self._glyph_index(ch)
            adv, contours = self._glyph(gid)
            for contour in contours:
                # expand quadratic off-curve points into line segments
                pts = []
                n = len(contour)
                if n == 0:
                    continue
                # build point list with implied on-curve midpoints
                seq = []
                for i in range(n):
                    px, py, on = contour[i]
                    qx, qy, qon = contour[(i + 1) % n]
                    seq.append((px, py, on))
                    if not on and not qon:
                        seq.append(((px + qx) / 2, (py + qy) / 2, True))
                # walk the contour, flattening quadratics
                flat = []
                i = 0
                start_pt = None
                for (px, py, on) in seq:
                    if on:
                        if start_pt is None:
                            start_pt = (px, py)
                        flat.append((px, py))
                # simpler: sample each quadratic segment
                flat = []
                m = len(seq)
                # find first on-curve point
                first = 0
                while first < m and not seq[first][2]:
                    first += 1
                if first >= m:
                    continue
                cur = seq[first]
                flat.append((cur[0], cur[1]))
                i = first
                for _ in range(m):
                    i = (i + 1) % m
                    px, py, on = seq[i]
                    if on:
                        flat.append((px, py))
                    else:
                        nx, ny, _ = seq[(i + 1) % m]
                        for t in range(1, 5):
                            tt = t / 5.0
                            bx = (1 - tt) ** 2 * flat[-1][0] + 2 * (1 - tt) * tt * px + tt * tt * nx
                            by = (1 - tt) ** 2 * flat[-1][1] + 2 * (1 - tt) * tt * py + tt * tt * ny
                            flat.append((bx, by))
                        flat.append((nx, ny))
                # scanline fill
                if len(flat) >= 3:
                    ys = [p[1] for p in flat]
                    y0 = int(min(ys) + y)
                    y1 = int(max(ys) + y)
                    for yy in range(max(0, y0), min(H, y1 + 1)):
                        xs = []
                        n2 = len(flat)
                        for k in range(n2):
                            ax, ay = flat[k]
                            bx, by = flat[(k + 1) % n2]
                            ay += y
                            by += y
                            if (ay <= yy < by) or (by <= yy < ay):
                                xs.append(cx + ax + (yy - ay) * (bx - ax) / (by - ay))
                        xs.sort()
                        for k in range(0, len(xs) - 1, 2):
                            for xx in range(max(0, int(xs[k])), min(W, int(xs[k + 1]) + 1)):
                                cv.set(xx, yy, color)
            cx += adv


FONTS = {}


def font(bold, size):
    key = (bold, size)
    if key not in FONTS:
        FONTS[key] = Font(F_BOLD if bold else F_REG, size)
    return FONTS[key]


def wrap(text, bold, size, width):
    f = font(bold, size)
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if f.text_width(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_text(cv, x, y, text, bold, size, color, width=None):
    """Draw (possibly wrapped) text; returns height used."""
    if width is None:
        font(bold, size).draw(cv, x, y, text, color)
        return size
    lines = wrap(text, bold, size, width)
    yy = y
    for ln in lines:
        font(bold, size).draw(cv, x, yy, ln, color)
        yy += int(size * 1.25)
    return yy - y


def trunc(text, bold, size, width):
    f = font(bold, size)
    if f.text_width(text) <= width:
        return text
    while text and f.text_width(text + "...") > width:
        text = text[:-1]
    return text + "..."


# ---------------------------------------------------------------- drawing
def draw_masthead(cv):
    cv.rect(0, 0, W, 80, NAVY)
    cv.rect(0, 80, W, 84, GOLD)
    font(True, 36).draw(cv, 24, 8, "THE WORLD TODAY", (255, 255, 255))
    font(True, 17).draw(cv, 24, 50, "Friday 27 November 2026", GOLD)
    right = "40 SOURCED STORIES  |  ONE DAY'S WORLD NEWS"
    rw = font(True, 13).text_width(right)
    font(True, 13).draw(cv, W - 24 - rw, 20, right, (255, 255, 255))
    sub = "Americas  -  Europe  -  Middle East  -  Asia-Pacific  -  Africa"
    sw = font(False, 12).text_width(sub)
    font(False, 12).draw(cv, W - 24 - sw, 48, sub, (200, 215, 235))


def draw_timeline(cv):
    y0 = 90
    font(True, 12).draw(cv, 24, y0, "UTC TIMELINE", NAVY)
    font(False, 11).draw(cv, 24, y0 + 18, "All times UTC", GREY)
    cv.vline(200, y0 + 2, y0 + 44, RULE)
    col_w = 262
    for i, (t, label) in enumerate(TIMELINE):
        col = i % 3
        row = i // 3
        x = 216 + col * col_w
        y = y0 + row * 24
        font(True, 12).draw(cv, x, y, t, RED)
        tw = font(True, 12).text_width(t)
        font(False, 11).draw(cv, x + tw + 6, y + 1,
                             trunc(label, False, 11, col_w - tw - 10), INK)


def project(lon, lat, x0, y0, w, h):
    """Equirectangular, latitude clipped to 75N..55S so the strip keeps
    the world's true proportions."""
    x = x0 + (lon + 180.0) / 360.0 * w
    y = y0 + (75.0 - lat) / 130.0 * h
    return int(x), int(y)


def draw_map(cv):
    x0, y0, w, h = 24, 144, 600, 190
    cv.rect(x0 - 4, y0 - 4, x0 + w + 4, y0 + h + 4, SEA)
    # graticule
    for lon in range(-150, 181, 30):
        gx, _ = project(lon, 0, x0, y0, w, h)
        for yy in range(y0, y0 + h, 4):
            if (yy // 4) % 2 == 0:
                cv.set(gx, yy, (210, 228, 240))
    for lat in (-30, 0, 30, 60):
        _, gy = project(0, lat, x0, y0, w, h)
        for xx in range(x0, x0 + w, 4):
            if (xx // 4) % 2 == 0:
                cv.set(xx, gy, (210, 228, 240))
    for poly in CONTINENTS:
        pts = [project(lon, lat, x0, y0, w, h) for lon, lat in poly]
        cv.poly(pts, LAND)
        cv.polyline(pts + [pts[0]], LAND_EDGE)
    for num, lon, lat, label in MARKERS:
        mx, my = project(lon, lat, x0, y0, w, h)
        cv.disc(mx, my, 8, RED)
        cv.ring(mx, my, 8, (255, 255, 255))
        s = str(num)
        tw = font(True, 10).text_width(s)
        font(True, 10).draw(cv, mx - tw / 2, my - 5, s, (255, 255, 255))
    # legend lines under the map
    font(False, 9).draw(cv, 24, y0 + h + 6,
                        "1 New York storm  -  2 Kyiv drones  -  3 Brussels summit  -  4 Gaza strikes", GREY)
    font(False, 9).draw(cv, 24, y0 + h + 18,
                        "5 Riyadh refinery  -  6 Hormuz tanker  -  7 Johannesburg  -  8 Wellington", GREY)


LEAD = [
    ("EU fails to agree Ukraine funding",
     "No deal on the budget or a EUR 45bn loan for Kyiv.", "AP"),
    ("Houthi strike hits Saudi refinery",
     "One worker killed in Jazan; coalition hits back.", "Reuters"),
    ("Thanksgiving storm cuts power to 900k",
     "Floods and outages; Macy's parade postponed.", "AP"),
    ("NZ coalition falls one seat short",
     "Final count leaves Luxon seeking a deal to stay.", "BBC"),
]


def draw_brief(cv):
    x, y, w, h = 640, 144, 360, 190
    cv.rect(x, y, x + w, y + h, SECTION_BG)
    cv.rect(x, y, x + w, y + 24, RED)
    font(True, 13).draw(cv, x + 10, y + 5, "THE DAY IN BRIEF", (255, 255, 255))
    yy = y + 32
    for head, detail, outlet in LEAD:
        font(True, 13).draw(cv, x + 10, yy,
                            trunc(head, True, 13, w - 52), INK)
        ow = font(True, 9).text_width(outlet)
        font(True, 9).draw(cv, x + w - 10 - ow, yy + 2, outlet, RED)
        font(False, 11).draw(cv, x + 10, yy + 17,
                             trunc(detail, False, 11, w - 20), (70, 70, 70))
        yy += 40
        if yy < y + h - 4:
            cv.hline(x + 10, x + w - 10, yy - 6, RULE)


def draw_sections(cv):
    box_w, box_h = 500, 144
    gx, gy = 8, 366
    for idx, (name, stories) in enumerate(SECTIONS):
        col, row = idx % 2, idx // 2
        x = gx + col * (box_w + 8)
        y = gy + row * (box_h + 4)
        cv.rect(x, y, x + box_w, y + box_h, SECTION_BG)
        cv.rect(x, y, x + box_w, y + 24, HEAD_BG)
        font(True, 13).draw(cv, x + 10, y + 5, name, (255, 255, 255))
        cnt = "%d stories" % len(stories)
        cw = font(False, 10).text_width(cnt)
        font(False, 10).draw(cv, x + box_w - 10 - cw, y + 7, cnt, (190, 205, 225))
        yy = y + 27
        for head, detail, outlet in stories:
            font(True, 11).draw(cv, x + 10, yy,
                                trunc(head, True, 11, box_w - 52), INK)
            ow = font(True, 9).text_width(outlet)
            font(True, 9).draw(cv, x + box_w - 10 - ow, yy + 1, outlet, RED)
            font(False, 10).draw(cv, x + 10, yy + 13,
                                 trunc(detail, False, 10, box_w - 20), (70, 70, 70))
            yy += 23
        # thin rule under the box
        cv.hline(x, x + box_w, y + box_h - 1, RULE)


def draw_footer(cv):
    y0 = 960
    cv.rect(0, y0, W, H, NAVY)
    cv.rect(0, y0, W, y0 + 3, GOLD)
    total = sum(len(s) for _, s in SECTIONS)
    line1 = "%d STORIES  |  Sources: %s" % (total, SOURCES)
    font(True, 12).draw(cv, 24, y0 + 12, line1, (255, 255, 255))
    line2 = "Every story first reported Friday 27 November 2026 (UTC)  |  Drawn in code  |  The World Today"
    font(False, 11).draw(cv, 24, y0 + 32, line2, (190, 205, 225))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "./output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas()
    draw_masthead(cv)
    draw_timeline(cv)
    draw_map(cv)
    draw_brief(cv)
    draw_sections(cv)
    draw_footer(cv)
    write_png(os.path.join(out_dir, "entry.png"), bytes(cv.px))


if __name__ == "__main__":
    main()
