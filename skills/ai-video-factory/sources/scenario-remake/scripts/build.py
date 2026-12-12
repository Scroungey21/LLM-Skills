#!/usr/bin/env python3
"""
build.py: the text layer and the final cut for scenario-remake.

Reads an episode file (JSON), draws every title, HUD counter, caption, stage marker,
jump label, status chip, footer and end card in code (video models cannot draw exact
text), lays it over the generated clips, mixes music, voice and sound effects, and
writes a vertical MP4 plus a contact sheet.

usage:
  python3 build.py EPISODE.json --plan                  print the resolved timeline, render nothing
  python3 build.py EPISODE.json --stills 1,6.5,20       PNGs of the text layer at those seconds
  python3 build.py EPISODE.json --stills 1,8 --show-zone    the same, with the safe zone drawn
  python3 build.py EPISODE.json --preview               full-length text-only animatic over grey
  python3 build.py EPISODE.json                         the real build: EPISODE.mp4 + EPISODE.sheet.jpg
  options: --out PATH, --scale 0.5 (stills), --zone reels|none, --force (replace existing outputs)

Existing outputs are never replaced without --force. Every text block is checked against
the platform safe zone (default: Reels on a 9:16 frame, scaled to its size) and a warning
names any element that leaves it. Beats never overlap: a beat ends where the next one
starts, so two strings are never drawn on the same frame.

Needs Python 3.9+, Pillow, ffmpeg and ffprobe. Paths in the episode file are relative to it.
"""
import argparse, json, os, subprocess, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

# Text safe zone on a 1080x1920 frame (Instagram Reels): all text inside x 65 to 1015,
# y 269 to 1248, and nothing at x 853 or more below y 1152 (the like, comment and share
# column). Media may run under the platform UI; text may not. Scaled to the real frame.
ZONES = {"reels": {"box": (65, 269, 1015, 1248), "column": (853, 1152), "ref": (1080, 1920)}}

FONT_CANDIDATES = {
    "serif": [("/System/Library/Fonts/NewYork.ttf", {"Weight": 400}),
              ("/System/Library/Fonts/Supplemental/Georgia.ttf", None),
              ("/Library/Fonts/Georgia.ttf", None),
              ("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", None),
              ("C:/Windows/Fonts/georgia.ttf", None)],
    "serif_italic": [("/System/Library/Fonts/NewYorkItalic.ttf", {"Weight": 400}),
                     ("/System/Library/Fonts/Supplemental/Georgia Italic.ttf", None),
                     ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", None),
                     ("C:/Windows/Fonts/georgiai.ttf", None)],
    "serif_bold": [("/System/Library/Fonts/NewYork.ttf", {"Weight": 700}),
                   ("/System/Library/Fonts/Supplemental/Georgia Bold.ttf", None),
                   ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", None),
                   ("C:/Windows/Fonts/georgiab.ttf", None)],
    "serif_bold_italic": [("/System/Library/Fonts/NewYorkItalic.ttf", {"Weight": 700}),
                          ("/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf", None),
                          ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf", None),
                          ("C:/Windows/Fonts/georgiaz.ttf", None)],
    "mono": [("/System/Library/Fonts/SFNSMono.ttf", {"Weight": 500}),
             ("/System/Library/Fonts/Menlo.ttc", None),
             ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", None),
             ("C:/Windows/Fonts/consola.ttf", None)],
    "sans": [("/System/Library/Fonts/SFNS.ttf", {"Weight": 650}),
             ("/System/Library/Fonts/Helvetica.ttc", None),
             ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", None),
             ("C:/Windows/Fonts/arialbd.ttf", None)],
}

# Sizes are pixels on a 1920-tall frame; everything scales with the real height.
# Positions are fractions of the frame; the defaults keep every element inside the Reels zone.
LOOK = {
    "text": "#FFFFFF", "accent": "#F2B544", "dim": "#FFFFFFB0", "shadow": 0.55,
    "caption_style": "serif",          # serif | serif_italic | chip | words
    "caption_y": 0.56, "caption_size": 46, "caption_width": 0.84, "words_per_chunk": 3,
    "title_y": 0.17, "title_size": 66, "title_role": "serif",
    "hud_x": 0.07, "hud_y": 0.175, "hud_role": "serif", "hud_size": 70,
    "label_role": "mono", "label_size": 26, "sub_size": 28,
    "stage_y": 0.145, "jump_y": 0.40, "jump_size": 120,
    "row_size": 30, "row_gap": 190, "card_y": 0.32, "card_size": 44,
    "halo": 0.0,                       # soft dark smudge behind text on bright footage (0 to 1)
    "footer": None, "footer_size": 20, "footer_y": 0.635, "footer_align": "left",
    "fade": 0.25, "fonts": {},
}


def rgba(c):
    if isinstance(c, (list, tuple)):
        return tuple(c) + ((255,) if len(c) == 3 else ())
    c = c.lstrip("#")
    if len(c) == 6:
        c += "ff"
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4, 6))


def probe_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        sys.exit(f"cannot read duration of {path}")


class Fonts:
    def __init__(self, overrides, base):
        self.paths, self.cache = {}, {}
        for role, cands in FONT_CANDIDATES.items():
            if overrides.get(role):
                self.paths[role] = (os.path.join(base, overrides[role]), None)
                continue
            self.paths[role] = next(((p, ax) for p, ax in cands if os.path.exists(p)), None)

    def get(self, role, size):
        key = (role, int(size))
        if key in self.cache:
            return self.cache[key]
        entry = self.paths.get(role) or self.paths.get("serif")
        if entry is None:
            f = ImageFont.load_default(size=int(size))
        else:
            path, axes = entry
            f = ImageFont.truetype(path, int(size))
            if axes:
                try:
                    vals = []
                    for a in f.get_variation_axes():
                        n = a["name"].decode() if isinstance(a["name"], bytes) else a["name"]
                        if n == "Optical Size":
                            vals.append(min(a["maximum"], max(a["minimum"], size * 0.55)))
                        else:
                            vals.append(axes.get(n, a["default"]))
                    f.set_variation_by_axes(vals)
                except Exception:
                    # Not a variable font, or a Pillow without variation support: the font's
                    # default instance is used as it is.
                    pass
        self.cache[key] = f
        return f


def parse_rich(text):
    """'Water *boils* here' -> [('Water',0),('boils',1),('here',0)]. *a b* spans words."""
    out, emph = [], False
    for w in str(text).replace("\n", " \n ").split(" "):
        if w == "\n":
            out.append(("\n", False))
            continue
        if not w.strip():
            continue
        if w.startswith("*"):
            w, emph = w[1:], True
        # closing star, also before trailing punctuation: '*20 seconds*,' -> 'seconds,' accented
        k = w.rfind("*")
        end = k != -1 and all(c in ".,;:!?…)”’\"'" for c in w[k + 1:])
        if end:
            w = w[:k] + w[k + 1:]
        if w:
            out.append((w, emph))
        if end:
            emph = False
    return out


def zone_rects(name, W, H):
    """The zone scaled to a W x H frame: (box, column) in pixels, or None."""
    z = ZONES.get(name or "")
    if not z:
        return None
    rw, rh = z["ref"]
    if abs(W / H - rw / rh) > 0.01:
        print(f"  ! the {name} zone is for {rw}x{rh} frames; {W}x{H} is not checked (--zone none to silence)")
        return None
    k = W / rw
    x0, y0, x1, y1 = z["box"]
    cx, cy = z["column"]
    return (x0 * k, y0 * k, x1 * k, y1 * k), (cx * k, cy * k)


class Renderer:
    def __init__(self, ep, base, zone="reels"):
        self.W, self.H = ep.get("size", [1080, 1920])
        self.s = self.H / 1920.0
        self.look = dict(LOOK, **ep.get("look", {}))
        self.fonts = Fonts(self.look.get("fonts", {}), base)
        self.base = base
        self.blocks, self.faded, self.warned = {}, {}, set()
        self.zone = zone_rects(zone, self.W, self.H)

    def px(self, v):
        return max(1, int(round(v * self.s)))

    # ---- one cached RGBA block of text -------------------------------------------------
    def block(self, text, role, size, color=None, align="center", max_w=None, upper=False,
              tracking=0.0, shadow=True, chip=None, box_emph=False, line_h=1.18, halo=0.0):
        key = json.dumps([text, role, size, color, align, max_w, upper, tracking, shadow, chip,
                          box_emph, line_h, halo])
        if key in self.blocks:
            return key, self.blocks[key]
        lk = self.look
        font = self.fonts.get(role, self.px(size))
        col, acc = rgba(color or lk["text"]), rgba(lk["accent"])
        words = parse_rich(str(text).upper() if upper else text)
        tr = tracking * font.size

        def wlen(w):
            return font.getlength(w) + tr * max(0, len(w) - 1) if tr else font.getlength(w)
        space = font.getlength(" ") + tr
        def wrap(limit):
            lines, cur, cw = [], [], 0.0
            for w, e in words:
                if w == "\n":
                    lines.append((cur, cw)); cur, cw = [], 0.0
                    continue
                ww = wlen(w)
                if cur and cw + space + ww > limit:
                    lines.append((cur, cw)); cur, cw = [], 0.0
                cw = ww if not cur else cw + space + ww
                cur.append((w, e, ww))
            if cur:
                lines.append((cur, cw))
            return lines
        limit = max_w or 10 ** 9
        lines = wrap(limit)
        if max_w and len(lines) > 1:          # balance the lines: no short orphan line
            while limit > 50:
                trial = wrap(limit * 0.97)
                if len(trial) != len(lines):
                    break
                limit *= 0.97
                lines = trial
        asc, desc = font.getmetrics()
        lh = int((asc + desc) * line_h)
        pad = int(font.size * (1.9 if halo else 0.7))
        bw = int(max([l[1] for l in lines] or [1])) + 2 * pad
        bh = lh * max(1, len(lines)) - (lh - asc - desc) + 2 * pad
        under = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        du, dt = ImageDraw.Draw(under), ImageDraw.Draw(img)
        hm = Image.new("L", (bw, bh), 0) if halo else None
        for i, (ws, lw) in enumerate(lines):
            y = pad + i * lh
            x = pad if align == "left" else (bw - pad - lw if align == "right" else (bw - lw) / 2)
            if hm is not None:
                ImageDraw.Draw(hm).rectangle([x - font.size * 0.3, y + font.size * 0.05,
                                              x + lw + font.size * 0.3, y + asc + desc],
                                             fill=255)
            if chip:
                cx, cy = font.size * 0.45, font.size * 0.22
                du.rounded_rectangle([x - cx, y - cy, x + lw + cx, y + asc + desc + cy],
                                     radius=font.size * 0.3, fill=rgba(chip))
            for w, e, ww in ws:
                fill = col
                if e and box_emph:
                    bx, by = font.size * 0.18, font.size * 0.08
                    du.rounded_rectangle([x - bx, y - by, x + ww + bx, y + asc + desc + by],
                                         radius=font.size * 0.18, fill=acc)
                elif e:
                    fill = acc
                if tr:
                    xx = x
                    for ch in w:
                        dt.text((xx, y), ch, font=font, fill=fill)
                        xx += font.getlength(ch) + tr
                else:
                    dt.text((x, y), w, font=font, fill=fill)
                x += ww + space
        out = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        if hm is not None:
            hm = hm.filter(ImageFilter.GaussianBlur(font.size * 0.85))
            hm = hm.point(lambda v: int(min(255, v * 1.6) * halo))
            hs = Image.new("RGBA", (bw, bh), (0, 0, 0, 255))
            hs.putalpha(hm)
            out.alpha_composite(hs)
        if shadow and lk["shadow"] > 0 and not chip:
            m = img.getchannel("A").filter(ImageFilter.GaussianBlur(font.size * 0.22))
            m = m.point(lambda v: int(v * lk["shadow"]))
            sh = Image.new("RGBA", (bw, bh), (0, 0, 0, 255))
            sh.putalpha(m)
            out.alpha_composite(sh)
        out.alpha_composite(under)
        out.alpha_composite(img)
        self.blocks[key] = (out, pad)
        return key, (out, pad)

    def place(self, key, blk, anchor_x, y, align="center", valign="top", name=""):
        img, pad = blk
        x = anchor_x - pad if align == "left" else (anchor_x - img.width + pad if align == "right"
                                                    else anchor_x - img.width / 2)
        yy = y - pad if valign == "top" else y - img.height / 2
        x, yy = int(x), int(yy)
        self.check_zone(name, x + pad, yy + pad, x + img.width - pad, yy + img.height - pad)
        return (key, img, x, yy)

    def check_zone(self, name, l, t, r, b):
        """Warn once per element when its text leaves the safe zone."""
        if not self.zone or name in self.warned:
            return
        (x0, y0, x1, y1), (cx, cy) = self.zone
        why = []
        if l < x0 or r > x1:
            why.append(f"x {l:.0f} to {r:.0f} (zone {x0:.0f} to {x1:.0f})")
        if t < y0 or b > y1:
            why.append(f"y {t:.0f} to {b:.0f} (zone {y0:.0f} to {y1:.0f})")
        if r > cx and b > cy:
            why.append(f"reaches the button column (x over {cx:.0f} below y {cy:.0f})")
        if why:
            print(f"  ! '{name}' text leaves the safe zone: " + "; ".join(why))
            self.warned.add(name)

    def group_halo(self, items, name):
        """One soft dark zone behind a group of text items (HUD, card) for bright footage."""
        h = self.look.get("halo", 0)
        if not h or not items:
            return items
        x0 = min(i[2] for i in items); y0 = min(i[3] for i in items)
        x1 = max(i[2] + i[1].width for i in items); y1 = max(i[3] + i[1].height for i in items)
        w, hh = x1 - x0, y1 - y0
        m = self.px(40)
        key = f"halo/{w}/{hh}/{h}"
        if key not in self.blocks:
            im = Image.new("L", (w + 2 * m, hh + 2 * m), 0)
            ImageDraw.Draw(im).rounded_rectangle([m + self.px(30), m + self.px(30),
                                                  m + w - self.px(30), m + hh - self.px(30)],
                                                 radius=self.px(60), fill=int(255 * min(1, h * 1.1)))
            im = im.filter(ImageFilter.GaussianBlur(self.px(38)))
            blk = Image.new("RGBA", im.size, (0, 0, 0, 255))
            blk.putalpha(im)
            self.blocks[key] = (blk, 0)
        return [(key, self.blocks[key][0], x0 - m, y0 - m)] + items

    # ---- elements --------------------------------------------------------------------
    def title(self, text, y=None, size=None):
        lk = self.look
        k, b = self.block(text, lk["title_role"], size or lk["title_size"], align="center",
                          max_w=self.W * 0.82, halo=lk.get("title_halo", lk["halo"]))
        return self.place(k, b, self.W / 2, (y if y is not None else lk["title_y"]) * self.H,
                          name="title")

    def caption(self, text, t, s, e, style=None):
        lk = self.look
        st = style or lk["caption_style"]
        y = lk["caption_y"] * self.H
        if st == "words":
            words = str(text).split()
            n = max(1, int(lk["words_per_chunk"]))
            chunks = [" ".join(words[i:i + n]) for i in range(0, len(words), n)]
            span = max(0.1, (e - 0.15) - (s + 0.05))
            i = min(len(chunks) - 1, max(0, int((t - s - 0.05) / span * len(chunks))))
            chunk = chunks[i]
            if "*" not in chunk:
                ws = chunk.split()
                ws[-1] = "*" + ws[-1] + "*"
                chunk = " ".join(ws)
            k, b = self.block(chunk, "sans", lk["caption_size"] * 1.05, max_w=self.W * 0.9,
                              box_emph=True)
            return self.place(k, b, self.W / 2, y, valign="center", name="caption")
        role = {"serif": "serif", "serif_italic": "serif_italic", "serif_bold_italic": "serif_bold_italic",
                "chip": "sans"}.get(st, "serif")
        k, b = self.block(text, role, lk["caption_size"] * (0.9 if st == "chip" else 1.0),
                          max_w=self.W * lk["caption_width"],
                          chip="#000000B8" if st == "chip" else None,
                          halo=0.0 if st == "chip" else lk["halo"])
        return self.place(k, b, self.W / 2, y, valign="center", name="caption")

    def hud(self, h, value, right=False, rowvals=()):
        lk = self.look
        x = self.W * (1 - lk["hud_x"]) if right else self.W * lk["hud_x"]
        al = "right" if right else "left"
        y = lk["hud_y"] * self.H
        out = []
        if h.get("label"):
            k, b = self.block(h["label"], lk["label_role"], lk["label_size"], color=lk["dim"],
                              align=al, upper=True, tracking=0.14)
            out.append(self.place(k, b, x, y, align=al, name="hud"))
            if h.get("tag") and not right:
                k2, b2 = self.block(h["tag"], lk["label_role"], lk["label_size"] * 0.72,
                                    color="#FFFFFF70", align="left", upper=True, tracking=0.14)
                out.append(self.place(k2, b2, x + b[0].width - 2 * b[1] + self.px(14),
                                      y + self.px(3), align="left", name="hud"))
            y += b[0].height - 2 * b[1] + self.px(6)
        k, b = self.block(fmt_value(h, value), h.get("role", lk["hud_role"]),
                          h.get("size", lk["hud_size"]), align=al, line_h=1.0)
        out.append(self.place(k, b, x, y, align=al, name="hud"))
        y += b[0].height - 2 * b[1] + self.px(8)
        if h.get("sub"):
            sub = h["sub"]
            if "|" in sub:
                one, many = sub.split("|", 1)
                sub = one if abs(round(value) - 1) < 1e-9 else many
            k, b = self.block(sub, lk["label_role"], lk["sub_size"], color=lk["dim"],
                              align=al, upper=True, tracking=0.08)
            out.append(self.place(k, b, x, y, align=al, name="hud"))
            y += b[0].height - 2 * b[1] + self.px(6)
        for row, v in zip(h.get("rows", []), rowvals):
            k, b = self.block(row.get("label", ""), lk["label_role"], lk["row_size"] * 0.8,
                              color=lk["dim"], align="left", upper=True, tracking=0.14)
            out.append(self.place(k, b, x, y + self.px(3), align="left", name="hud"))
            k2, b2 = self.block(fmt_value(row, v), lk["label_role"], lk["row_size"], align="left")
            out.append(self.place(k2, b2, x + self.px(lk["row_gap"]), y, align="left", name="hud"))
            y += b2[0].height - 2 * b2[1] + self.px(5)
        if h.get("status"):
            k, b = self.block(h["status"], lk["label_role"], lk["row_size"] * 0.78,
                              color=lk["dim"], align="left", upper=True, tracking=0.14)
            out.append(self.place(k, b, x, y + self.px(2), align="left", name="hud"))
        return self.group_halo(out, "hud")

    def card(self, c):
        lk = self.look
        y = c.get("y", lk["card_y"]) * self.H
        out = []
        if c.get("label"):
            k, b = self.block(c["label"], lk["label_role"], c.get("label_size", lk["label_size"] * 0.85),
                              color=lk["dim"], upper=True, tracking=0.16)
            out.append(self.place(k, b, self.W / 2, y, name="card"))
            y += b[0].height - 2 * b[1] + self.px(8)
        k, b = self.block(c.get("value", ""), c.get("role", "mono"), c.get("size", lk["card_size"]),
                          line_h=1.0)
        out.append(self.place(k, b, self.W / 2, y, name="card"))
        y += b[0].height - 2 * b[1] + self.px(8)
        if c.get("sub"):
            k, b = self.block(c["sub"], "sans", c.get("sub_size", lk.get("card_sub_size", lk["sub_size"])),
                              color=c.get("sub_color", lk["dim"]), max_w=self.W * 0.78)
            out.append(self.place(k, b, self.W / 2, y, name="card"))
        return self.group_halo(out, "card")

    def stage(self, st):
        lk = self.look
        i, n = (st[0], st[1]) if isinstance(st, (list, tuple)) else (st["i"], st["n"])
        done = st[2] if isinstance(st, (list, tuple)) and len(st) > 2 else None
        label = st.get("label", "STAGE") if isinstance(st, dict) else "STAGE"
        y = lk["stage_y"] * self.H
        k, b = self.block(f"{label} {i} / {n}", lk["label_role"], lk["label_size"],
                          color=lk["dim"], upper=True, tracking=0.2)
        items = [self.place(k, b, self.W / 2, y, name="stage")]
        dot = self.px(10)
        gap = self.px(10)
        key = f"dots{i}/{n}/{done}/{dot}"
        if key not in self.blocks:
            im = Image.new("RGBA", (n * dot + (n - 1) * gap, dot), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            for j in range(n):
                x0 = j * (dot + gap)
                if (j < i) if done is None else (j < done):
                    d.ellipse([x0, 0, x0 + dot - 1, dot - 1], fill=rgba(lk["accent"]))
                elif done is not None and j == i - 1:
                    d.ellipse([x0, 0, x0 + dot - 1, dot - 1], fill=(255, 255, 255, 255))
                else:
                    d.ellipse([x0, 0, x0 + dot - 1, dot - 1], outline=rgba(lk["dim"]), width=2)
            self.blocks[key] = (im, 0)
        im = self.blocks[key][0]
        items.append((key, im, int(self.W / 2 - im.width / 2),
                      int(y + b[0].height - 2 * b[1] + self.px(12))))
        return items

    def jump(self, j):
        lk = self.look
        big, small = (j.get("big", ""), j.get("small")) if isinstance(j, dict) else (j, None)
        jd = j if isinstance(j, dict) else {}
        y = jd.get("y", lk["jump_y"]) * self.H
        k, b = self.block(big, "serif", jd.get("size", lk["jump_size"]), align="center", line_h=1.0)
        items = [self.place(k, b, self.W / 2, y, valign="center", name="jump")]
        if small:
            k2, b2 = self.block(small, lk["label_role"], lk["label_size"] * 1.2, align="center",
                                upper=True, tracking=0.3)
            ys = y + b[0].height / 2 - b[1] + self.px(10)
            items.append(self.place(k2, b2, self.W / 2, ys, name="jump"))
            if jd.get("rule"):
                w, hgt = int(self.W * 0.045), max(2, self.px(2))
                key = f"rule/{w}/{hgt}"
                if key not in self.blocks:
                    self.blocks[key] = (Image.new("RGBA", (w, hgt), (255, 255, 255, 200)), 0)
                items.append((key, self.blocks[key][0], int(self.W / 2 - w / 2),
                              int(ys + b2[0].height - 2 * b2[1] + self.px(14))))
        return items

    def chip(self, text):
        lk = self.look
        k, b = self.block(text, lk["label_role"], lk["label_size"], align="left", upper=True,
                          tracking=0.14, chip="#000000A0")
        return self.place(k, b, self.W * lk["hud_x"] + self.px(10),
                          (lk["caption_y"] - 0.075) * self.H, align="left", name="chip")

    def flash(self):
        if "flash" not in self.blocks:
            self.blocks["flash"] = (Image.new("RGBA", (self.W, self.H), (255, 255, 255, 255)), 0)
        return [("flash", self.blocks["flash"][0], 0, 0)]

    def footer(self, text):
        lk = self.look
        al = lk.get("footer_align", "left")
        k, b = self.block(text, lk["label_role"], lk["footer_size"], color=lk["dim"],
                          align=al, upper=True, tracking=0.12, shadow=False,
                          max_w=self.W * 0.6)
        x = {"left": self.W * lk["hud_x"], "right": self.W * (1 - lk["hud_x"])}.get(al, self.W / 2)
        y = lk["footer_y"] * self.H
        if self.zone:
            # A footer that wraps grows upward, so its last line stays inside the zone; a
            # one-line footer keeps its place.
            img, pad = b
            y = min(y, self.zone[0][3] - (img.height - 2 * pad))
        return self.place(k, b, x, y, align=al, name="footer")

    def end_card(self, e):
        lk = self.look
        key = "endbg"
        if key not in self.blocks:
            self.blocks[key] = (Image.new("RGBA", (self.W, self.H), rgba(e.get("bg", "#000000"))), 0)
        items = [(key, self.blocks[key][0], 0, 0)]
        y = self.H * e.get("y", 0.44)
        if e.get("logo"):
            if "endlogo" not in self.blocks:
                lg = Image.open(os.path.join(self.base, e["logo"])).convert("RGBA")
                w = int(self.W * e.get("logo_w", 0.46))
                lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
                self.blocks["endlogo"] = (lg, 0)
            lg = self.blocks["endlogo"][0]
            items.append(("endlogo", lg, (self.W - lg.width) // 2, int(y - self.px(150) - lg.height)))
        if e.get("kicker"):
            k, b = self.block(e["kicker"], lk["label_role"], lk["label_size"], color=lk["dim"],
                              upper=True, tracking=0.2, shadow=False)
            items.append(self.place(k, b, self.W / 2, y - self.px(70), name="end"))
        k, b = self.block(e.get("title", ""), "serif", e.get("size", lk["title_size"] * 0.85),
                          max_w=self.W * 0.8, shadow=False)
        items.append(self.place(k, b, self.W / 2, y, name="end"))
        y += b[0].height - b[1] + self.px(10)
        if e.get("epilogue"):
            k, b3 = self.block(e["epilogue"], lk["label_role"], lk["label_size"], color="#FFFFFF90",
                               upper=True, tracking=0.12, shadow=False, max_w=self.W * 0.78)
            items.append(self.place(k, b3, self.W / 2, y, name="end"))
            y += b3[0].height - 2 * b3[1] + self.px(26)
        subs = e.get("sub", [])
        y += self.px(18)
        for i, line in enumerate([subs] if isinstance(subs, str) else subs):
            if i == 0:   # the comment-bait question: big, italic, accent
                k, b2 = self.block(line, "serif_italic", e.get("sub_size", lk["title_size"] * 0.62),
                                   color=lk["accent"], shadow=False, max_w=self.W * 0.8)
            else:
                k, b2 = self.block(line, lk["label_role"], lk["label_size"], color=lk["dim"],
                                   upper=True, tracking=0.12, shadow=False, max_w=self.W * 0.8)
            items.append(self.place(k, b2, self.W / 2, y, name="end"))
            y += b2[0].height - 2 * b2[1] + self.px(16)
        return items

    # ---- timed overlays: text, stamps, lines, full-frame fills ---------------------
    def overlay(self, o, t):
        lk = self.look
        if o.get("fill"):
            key = f"fill/{o['fill']}"
            if key not in self.blocks:
                self.blocks[key] = (Image.new("RGBA", (self.W, self.H), rgba(o["fill"])), 0)
            return [(key, self.blocks[key][0], 0, 0)]
        if o.get("grad"):          # {"grad": [y0, y1, a0, a1], "color": "#000000"}: vertical ramp
            y0, y1, a0, a1 = o["grad"]
            key = "grad/" + json.dumps([o["grad"], o.get("color", "#000000")])
            if key not in self.blocks:
                hh = max(1, int((y1 - y0) * self.H))
                col = rgba(o.get("color", "#000000"))[:3]
                m = Image.linear_gradient("L").resize((1, hh)).point(lambda v: int(255 * (a0 + (a1 - a0) * v / 255)))
                im = Image.new("RGBA", (1, hh), col + (255,))
                im.putalpha(m)
                self.blocks[key] = (im.resize((self.W, hh)), 0)
            return [(key, self.blocks[key][0], 0, int(y0 * self.H))]
        if o.get("smudge"):        # {"smudge": [x, y, rx, ry, a]}: soft dark cloud behind text
            x, y, rx, ry, a = o["smudge"]
            key = "smudge/" + json.dumps(o["smudge"])
            if key not in self.blocks:
                w, hh = int(rx * 2 * self.W), int(ry * 2 * self.H)
                m = Image.new("L", (w, hh), 0)
                ImageDraw.Draw(m).ellipse([w * 0.2, hh * 0.2, w * 0.8, hh * 0.8], fill=int(255 * a))
                m = m.filter(ImageFilter.GaussianBlur(min(w, hh) * 0.16))
                im = Image.new("RGBA", (w, hh), rgba(o.get("color", "#000000"))[:3] + (255,))
                im.putalpha(m)
                self.blocks[key] = (im, 0)
            im = self.blocks[key][0]
            return [(key, im, int(x * self.W - im.width / 2), int(y * self.H - im.height / 2))]
        if o.get("rect"):          # {"rect": [x0, y0, x1, y1], "color", "width", "fill"}
            x0, y0, x1, y1 = o["rect"]
            key = "rect/" + json.dumps([o["rect"], o.get("color"), o.get("width"), o.get("fill")])
            if key not in self.blocks:
                w, hh = int((x1 - x0) * self.W), int((y1 - y0) * self.H)
                im = Image.new("RGBA", (w, hh), (0, 0, 0, 0))
                ImageDraw.Draw(im).rectangle([0, 0, w - 1, hh - 1], fill=rgba(o["fill"]) if o.get("fill") else None,
                                             outline=rgba(o.get("color", lk["accent"])),
                                             width=max(1, self.px(o.get("width", 3))))
                self.blocks[key] = (im, 0)
            return [(key, self.blocks[key][0], int(x0 * self.W), int(y0 * self.H))]
        if o.get("line"):
            x0, y0, x1, y1 = o["line"]
            w = max(1, int(abs(x1 - x0) * self.W)); hgt = max(1, self.px(o.get("width", 2)))
            key = f"line/{w}/{hgt}/{o.get('color', '#FFFFFF60')}"
            if key not in self.blocks:
                self.blocks[key] = (Image.new("RGBA", (w, hgt), rgba(o.get("color", "#FFFFFF60"))), 0)
            return [(key, self.blocks[key][0], int(min(x0, x1) * self.W), int(y0 * self.H))]
        if o.get("stamp"):
            st = o["stamp"]
            col = st.get("color", lk["accent"])
            key = "stamp/" + json.dumps(st)
            if key not in self.blocks:
                k1, b1 = self.block(st.get("label", "RESULT"), lk["label_role"], st.get("label_size", 20),
                                    color=col, upper=True, tracking=0.3, shadow=False)
                k2, b2 = self.block(st["text"], "serif_bold", st.get("size", 56), color=col,
                                    upper=True, shadow=False, line_h=1.0)
                i1, p1 = b1; i2, p2 = b2
                w1, h1 = i1.width - 2 * p1, i1.height - 2 * p1
                w2, h2 = i2.width - 2 * p2, i2.height - 2 * p2
                pad, gap, bw = self.px(22), self.px(6), max(2, self.px(3))
                W2 = max(w1, w2) + 2 * pad; H2 = h1 + gap + h2 + 2 * pad
                im = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
                d = ImageDraw.Draw(im)
                d.rectangle([0, 0, W2 - 1, H2 - 1], fill=rgba(st.get("fill", "#0000008C")),
                            outline=rgba(col), width=bw)
                im.alpha_composite(i1, (int((W2 - w1) / 2 - p1), pad - p1))
                im.alpha_composite(i2, (int((W2 - w2) / 2 - p2), pad + h1 + gap - p2))
                im = im.rotate(o.get("rotate", -4), resample=Image.BICUBIC, expand=True)
                self.blocks[key] = (im, 0)
            img = self.blocks[key][0]
        else:
            txt = o.get("text", "")
            if o.get("count"):
                c = o["count"]
                txt = txt.replace("{n}", fmt_value(c, counter(c, t, o["t0"], o["t0"] + c.get("over", 1.8))))
            k, (img, pad) = self.block(txt, o.get("role", "serif"), o.get("size", 40), color=o.get("color"),
                                       align=o.get("align", "center"), max_w=self.W * o["max_w"] if o.get("max_w") else None,
                                       upper=o.get("upper", False), tracking=o.get("tracking", 0.0),
                                       shadow=o.get("shadow", True), line_h=o.get("line_h", 1.18))
            key = k
            if o.get("box"):
                bx = o["box"]
                key = k + "/box/" + json.dumps(bx)
                if key not in self.blocks:
                    im = img.copy()
                    d = ImageDraw.Draw(im)
                    m = pad - self.px(bx.get("pad", 10))
                    d.rectangle([m, m, im.width - m - 1, im.height - m - 1], outline=rgba(bx.get("color", lk["accent"])),
                                width=max(2, self.px(bx.get("width", 2))))
                    self.blocks[key] = (im, pad)
                img = self.blocks[key][0]
            # place by anchor, then convert to a padless image position
            al = o.get("align", "center")
            ax = o.get("x", 0.5) * self.W
            x = ax - pad if al == "left" else (ax - img.width + pad if al == "right" else ax - img.width / 2)
            yy = o.get("y", 0.5) * self.H - (img.height / 2 if o.get("valign") == "center" else pad)
            return [self._pop(key, img, x, yy, o, t, pad)]
        ax, ay = o.get("x", 0.5) * self.W, o.get("y", 0.5) * self.H
        if o.get("anchor") == "left":      # stamp sits in a left-aligned HUD slot
            return [self._pop(key, img, ax, ay - img.height / 2, o, t)]
        return [self._pop(key, img, ax - img.width / 2, ay - img.height / 2, o, t)]

    def _pop(self, key, img, x, y, o, t, pad=0):
        """Optional pop-in: scale from o['pop'] (e.g. 1.15) to 1 over 0.18 s, about the centre."""
        label = o.get("text") or (o.get("stamp") or {}).get("text") or "overlay"
        self.check_zone(f"overlay '{str(label)[:24]}'", x + pad, y + pad, x + img.width - pad, y + img.height - pad)
        sc = 1.0
        if o.get("pop"):
            p = min(1.0, max(0.0, (t - o["t0"]) / 0.18))
            sc = round(1 + (float(o["pop"]) - 1) * (1 - ease(p, "out")), 2)
        if sc != 1.0:
            k2 = f"{key}/s{sc}"
            if k2 not in self.blocks:
                self.blocks[k2] = (img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))),
                                              Image.LANCZOS), 0)
            im2 = self.blocks[k2][0]
            return (k2, im2, int(x - (im2.width - img.width) / 2), int(y - (im2.height - img.height) / 2))
        return (key, img, int(x), int(y))

    # ---- compositing -----------------------------------------------------------------
    def faded_img(self, key, img, a):
        a = round(a, 2)
        if a >= 0.995:
            return img
        fk = (key, a)
        if fk not in self.faded:
            if len(self.faded) > 4000:
                self.faded.clear()
            im = img.copy()
            im.putalpha(ImageChops.multiply(img.getchannel("A"),
                                            Image.new("L", img.size, int(255 * a))))
            self.faded[fk] = im
        return self.faded[fk]

    def compose(self, items):
        canvas = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        for key, img, x, y, a in items:
            if a <= 0.005:
                continue
            im = self.faded_img(key, img, a)
            cx, cy = max(0, -x), max(0, -y)
            if cx or cy:
                im = im.crop((cx, cy, im.width, im.height))
            canvas.alpha_composite(im, (max(0, x), max(0, y)))
        return canvas


def fmt_value(h, v):
    f = h.get("fmt", "{v:,.0f}")
    if "{mmss}" in f:
        sec = max(0, int(round(v)))
        f = f.replace("{mmss}", f"{sec // 60}:{sec % 60:02d}")
    if "{clock}" in f:
        sec = int(v) % 86400
        f = f.replace("{clock}", f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}")
    if "{num}" in f:
        f = f.replace("{num}", smart_num(v))
    if "{big}" in f:   # 12.5 billion, 2 quadrillion; plain digits below a million
        f = f.replace("{big}", big_num(v))
    if "{len}" in f:
        f = f.replace("{len}", unit_fmt(v, [(1, "m"), (1e-2, "cm"), (1e-3, "mm"), (1e-6, "µm"), (1e-9, "nm")]))
    if "{mass}" in f:
        f = f.replace("{mass}", unit_fmt(v, [(1, "kg"), (1e-3, "g"), (1e-6, "mg"), (1e-9, "µg"),
                                             (1e-12, "ng"), (1e-15, "pg"), (1e-18, "fg"), (1e-21, "ag")]))
    if "{dhm}" in f:   # v in minutes
        m = max(0, int(round(v * 60))) // 60
        sec = max(0, int(round(v * 60))) % 60
        d, h, mm = m // 1440, m % 1440 // 60, m % 60
        f = f.replace("{dhm}", f"{d} d {h:02d} h {mm:02d} m" if d else (f"{h} h {mm:02d} m" if h else f"{mm} min {sec:02d} s"))
    return f.format(v=v)


def smart_num(v):
    a = abs(v)
    if a >= 100:
        return f"{v:,.0f}"
    if a >= 1:
        return f"{v:,.2f}".rstrip("0").rstrip(".")
    if a == 0:
        return "0"
    import math
    d = max(0, -int(math.floor(math.log10(a))) + 1)
    return f"{v:.{d}f}".rstrip("0").rstrip(".")


def big_num(v):
    for scale, name in ((1e15, "quadrillion"), (1e12, "trillion"), (1e9, "billion"), (1e6, "million")):
        if abs(v) >= scale * 0.9995:
            x = v / scale
            txt = f"{x:,.0f}" if abs(x) >= 100 else f"{x:.1f}".rstrip("0").rstrip(".")
            return f"{txt} {name}"
    return smart_num(v)


def unit_fmt(v, units):
    for scale, name in units:
        if abs(v) >= scale * 0.9995 or scale == units[-1][0]:
            x = v / scale
            txt = f"{x:,.0f}" if abs(x) >= 100 else (f"{x:.1f}".rstrip("0").rstrip(".") if abs(x) >= 10 else f"{x:.2f}".rstrip("0").rstrip("."))
            return f"{txt} {name}"
    return f"{v}"


def ease(p, kind):
    p = min(1.0, max(0.0, p))
    if kind == "linear":
        return p
    if kind == "in":
        return p ** 3
    if kind == "out":
        return 1 - (1 - p) ** 3
    return p * p * (3 - 2 * p)


def counter(h, t, s, e):
    a, b = float(h["from"]), float(h["to"])
    p = (t - s) / max(1e-6, h.get("over", e - s))
    curve = h.get("curve", "inout")
    if "land" in h:            # jump grammar: fast roll to a round number, then a slow creep
        r, L = float(h.get("roll", 0.8)), float(h["land"])
        if t - s < r:
            return a + (L - a) * ease((t - s) / r, "out")
        return L + (b - L) * min(1.0, max(0.0, (t - s - r) / max(1e-6, e - s - r)))
    if curve == "step":
        return b
    if curve == "exp" and a > 0 and b > 0:
        return a * (b / a) ** min(1.0, max(0.0, p))
    if curve == "expout" and a > 0 and b > 0:
        return a * (b / a) ** ease(p, "out")
    return a + (b - a) * ease(p, curve)


def resolve(ep, base):
    t, last = 0.0, {}
    vo_off = ep.get("vo_offset", 0.15)
    for b in ep["beats"]:
        if "start" in b:
            t = float(b["start"])
        b["_s"] = t
        if "end" in b:
            b["_e"] = float(b["end"])
        elif "dur" in b:
            b["_e"] = t + float(b["dur"])
        elif b.get("vo"):
            b["_e"] = t + vo_off + probe_duration(os.path.join(base, b["vo"])) + ep.get("vo_pad", 0.35)
        else:
            b["_e"] = t + 3.0
        t = b["_e"]
        for slot in ("hud", "hud2"):
            h = b.get(slot)
            if h:
                h.setdefault("from", last.get(slot, h["to"]))
                last[slot] = h["to"]
                for row in h.get("rows", []):
                    rk = slot + ":" + row.get("label", "")
                    row.setdefault("from", last.get(rk, row["to"]))
                    row.setdefault("curve", h.get("curve", "inout"))
                    last[rk] = row["to"]
    beats = ep["beats"]
    # A beat ends where the next one starts. Without this, start + dur in floating point can
    # run a hair past the next beat's start, and the frame on that boundary draws both beats'
    # strings on top of each other (a status that read "Powered" then "Signed" showed "Signedd").
    for b in beats:
        b["_s"], b["_e"] = round(b["_s"], 6), round(b["_e"], 6)
    for i in range(len(beats) - 1):
        a, n = beats[i], beats[i + 1]
        if a["_e"] > n["_s"]:
            if a["_e"] - n["_s"] > 0.001:
                print(f"  ! beat {i + 1} runs {a['_e'] - n['_s']:.2f} s into beat {i + 2}: it now ends at {n['_s']:.2f} s")
            a["_e"] = n["_s"]
    for i, b in enumerate(beats):
        for slot in ("hud", "hud2", "stage"):
            prev = beats[i - 1].get(slot) if i > 0 else None
            nxt = beats[i + 1].get(slot) if i + 1 < len(beats) else None
            b.setdefault("_fin", {})[slot] = prev is None
            b.setdefault("_fout", {})[slot] = nxt is None
        for slot in ("card", "caption"):      # identical card/caption across beats: no blink
            prev = beats[i - 1].get(slot) if i > 0 else None
            nxt = beats[i + 1].get(slot) if i + 1 < len(beats) else None
            b.setdefault("_fin", {})[slot] = prev != b.get(slot)
            b.setdefault("_fout", {})[slot] = nxt != b.get(slot)
    t = beats[-1]["_e"] if beats else 0.0
    end = ep.get("end")
    if end:
        end["_s"] = round(float(end.get("start", t)), 6)
        end["_e"] = round(end["_s"] + float(end.get("dur", 3.0)), 6)
        if beats and beats[-1]["_e"] > end["_s"]:
            beats[-1]["_e"] = end["_s"]
        t = end["_e"]
    ep["_total"] = round(t, 3)
    # Two strings in the same place must hard-switch, never cross-fade: a dissolve shows both
    # for a few frames and reads as a typo.
    texts = [o for o in ep.get("overlays", []) if o.get("text") or o.get("count")]
    for i, a in enumerate(texts):
        for o in texts[i + 1:]:
            same = (a.get("x", 0.5), a.get("y", 0.5)) == (o.get("x", 0.5), o.get("y", 0.5))
            lo, hi = max(float(a["t0"]), float(o["t0"])), min(float(a["t1"]), float(o["t1"]))
            if same and hi > lo and a.get("text") != o.get("text"):
                print(f"  ! overlays '{a.get('text', '')[:20]}' and '{o.get('text', '')[:20]}' share a place "
                      f"from {lo:.2f} to {hi:.2f} s: end one where the other starts, with fade 0 between them")
    return ep


def alpha(t, s, e, fade, fin=True, fout=True):
    if t < s or t >= e:
        return 0.0
    a = 1.0
    if fin and fade > 0:
        a = min(a, (t - s) / fade)
    if fout and fade > 0:
        a = min(a, (e - t) / fade)
    return max(0.0, min(1.0, a))


def frame_items(r, ep, t):
    fade = r.look["fade"]
    items = []

    def add(elems, a):
        for el in (elems if isinstance(elems, list) else [elems]):
            items.append((*el, a))
    end = ep.get("end")
    footer = ep.get("footer", r.look.get("footer"))
    def overlays(under):
        for o in ep.get("overlays", []):
            if bool(o.get("under")) != under:
                continue
            t0, t1 = float(o["t0"]), float(o["t1"])
            if t0 <= t < t1:
                f = o.get("fade", fade)
                a = alpha(t, t0, t1, f, o.get("fin", True), o.get("fout", True)) * o.get("alpha", 1.0)
                add(r.overlay(o, t), a)
    overlays(True)
    for b in ep["beats"]:      # white ramps up just before a cut (the flash then fades after it)
        fp = float(b.get("flash_pre", 0) or 0)
        if fp and b["_s"] - fp <= t < b["_s"]:
            add(r.flash(), (t - (b["_s"] - fp)) / fp)
    for b in ep["beats"]:
        s, e = b["_s"], b["_e"]
        if not (s <= t < e):
            continue
        if b.get("flash") and t < s + float(b["flash"]):
            add(r.flash(), 1.0 - (t - s) / float(b["flash"]))
        if b.get("title"):
            add(r.title(b["title"]), alpha(t, s, e, fade * 1.6))
        for slot, right in (("hud", False), ("hud2", True)):
            if b.get(slot):
                rv = [counter(row, t, s, e) for row in b[slot].get("rows", [])]
                add(r.hud(b[slot], counter(b[slot], t, s, e), right, rv),
                    alpha(t, s, e, fade, b["_fin"][slot], b["_fout"][slot]))
        if b.get("stage"):
            add(r.stage(b["stage"]), alpha(t, s, e, fade, b["_fin"]["stage"], b["_fout"]["stage"]))
        if b.get("jump"):
            jd = b["jump"].get("dur", 1.6) if isinstance(b["jump"], dict) else 1.6
            add(r.jump(b["jump"]), alpha(t, s, s + jd, fade))
        if b.get("chip"):
            add(r.chip(b["chip"]), alpha(t, s, e, fade))
        if b.get("card"):
            fin = b["_fin"]["card"]
            cs = s + (b.get("card_delay", 0.3) if fin else 0)
            add(r.card(b["card"]), alpha(t, cs, e, fade, fin, b["_fout"]["card"]))
        if b.get("caption"):
            fin = b["_fin"]["caption"]
            cs = s + (b.get("caption_delay", 0.15) if fin else 0)
            add(r.caption(b["caption"], t, cs, e, b.get("caption_style")),
                alpha(t, cs, e, fade, fin, b["_fout"]["caption"]))
    overlays(False)
    if footer and not (end and t >= end["_s"]) and t < ep.get("footer_until", 1e9):
        add(r.footer(footer), 1.0)
    if end and t >= end["_s"]:
        add(r.end_card(end), alpha(t, end["_s"], end["_e"] + 1, 0.5, True, False))
    return items


def plan(ep):
    print(f"total {ep['_total']:.2f} s")
    for i, b in enumerate(ep["beats"], 1):
        what = (b.get("title") or b.get("caption") or "").replace("*", "")
        h = b.get("hud")
        hv = f"  [{fmt_value(h, float(h['from']))} -> {fmt_value(h, float(h['to']))}]" if h else ""
        print(f"{i:>3}  {b['_s']:6.2f}-{b['_e']:6.2f}  ({b['_e'] - b['_s']:4.1f}s)  {what[:70]}{hv}")
    if ep.get("end"):
        e = ep["end"]
        print(f"end  {e['_s']:6.2f}-{e['_e']:6.2f}  end card: {e.get('title', '')}")


def inputs(ep, base):
    """Every file the episode reads: clips, music, voice, sound effects and fonts."""
    files = [c if isinstance(c, str) else c["file"] for c in ep.get("clips", [])]
    files += [ep[k] for k in ("music", "voice_track") if ep.get(k)]
    files += [b["vo"] for b in ep["beats"] if b.get("vo")]
    files += [x["file"] for x in ep.get("sfx", [])]
    files += [f for f in ep.get("look", {}).get("fonts", {}).values() if f]
    return [os.path.abspath(os.path.join(base, f)) for f in files]


def build(ep, base, out, preview, zone="reels"):
    r = Renderer(ep, base, zone)
    W, H, fps, T = r.W, r.H, int(ep.get("fps", 30)), ep["_total"]
    nframes = int(round(T * fps))
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-stats"]
    filt, n_in = [], 0
    clips = [] if preview else ep.get("clips", [])
    if clips:
        labels = []
        for k, c in enumerate(clips):
            c = {"file": c} if isinstance(c, str) else c
            path = os.path.join(base, c["file"])
            if not os.path.exists(path):
                sys.exit(f"missing clip: {path} (download the shots first, or use --preview)")
            if path.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                cmd += ["-loop", "1", "-framerate", str(fps), "-t", str(c.get("dur", 4)), "-i", path]
            else:
                cmd += ["-i", path]
            pre = ""
            if "in" in c or "out" in c:
                pre += f"trim=start={c.get('in', 0)}" + (f":end={c['out']}" if "out" in c else "") + ",setpts=PTS-STARTPTS,"
            if c.get("reverse"):
                pre += "reverse,"
            if c.get("speed"):
                pre += f"setpts=(PTS-STARTPTS)/{float(c['speed'])},"
            filt.append(f"[{n_in}:v]{pre}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                        f"fps={fps},setsar=1,setpts=PTS-STARTPTS[c{k}]")
            labels.append(f"[c{k}]")
            n_in += 1
        filt.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=0[cat]")
        filt.append(f"[cat]tpad=stop_mode=clone:stop_duration={T},trim=duration={T},"
                    f"setpts=PTS-STARTPTS[bg]")
        foot = sum((probe_duration(os.path.join(base, (c if isinstance(c, str) else c["file"])))
                    if not str(c if isinstance(c, str) else c["file"]).lower().endswith(
                        (".png", ".jpg", ".jpeg", ".webp"))
                    else (c.get("dur", 4) if isinstance(c, dict) else 4)) for c in clips)
        if foot + 0.05 < T and not any(isinstance(c, dict) and ({"in", "out", "speed"} & set(c)) for c in clips):
            print(f"  ! footage is {foot:.1f}s but the timeline is {T:.1f}s: the last frame will hold")
    else:
        cmd += ["-f", "lavfi", "-i", f"color=c=0x3a3f47:s={W}x{H}:r={fps}:d={T}"]
        filt.append(f"[{n_in}:v]setsar=1[bg]")
        n_in += 1
    if ep.get("blur_cuts"):
        win = ep.get("blur_window", [0.15, 0.2])
        expr = "+".join(f"between(t,{c - win[0]:.3f},{c + win[1]:.3f})" for c in ep["blur_cuts"])
        filt.append(f"[bg]gblur=sigma={ep.get('blur_sigma', 22)}:enable='{expr}'[bgb]")
        bg = "[bgb]"
    else:
        bg = "[bg]"
    ov = n_in
    cmd += ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    n_in += 1
    filt.append(f"{bg}[{ov}:v]overlay=0:0:format=auto,format=yuv420p[v]")

    # audio: music bed (ducked under voice), per-beat voice lines, optional sfx
    voices, music, sfx = [], None, []
    vo_off = ep.get("vo_offset", 0.15)
    if ep.get("voice_track"):
        voices.append((os.path.join(base, ep["voice_track"]), 0.0))
    for b in ep["beats"]:
        if b.get("vo"):
            voices.append((os.path.join(base, b["vo"]), b["_s"] + vo_off))
    for x in ep.get("sfx", []):
        sfx.append((os.path.join(base, x["file"]), float(x["at"]), x.get("gain_db", -6)))
    if ep.get("music"):
        music = os.path.join(base, ep["music"])

    def present(path, what):
        if os.path.exists(path):
            return True
        if preview:
            print(f"  ! {what} {os.path.relpath(path, base)} not found: left out of the preview")
            return False
        raise SystemExit(f"missing {what}: {path}")
    voices = [(p, at) for p, at in voices if present(p, "voice file")]
    sfx = [(p, at, g) for p, at, g in sfx if present(p, "sound effect")]
    if music and not present(music, "music file"):
        music = None
    vlab = []
    for k, (p, at) in enumerate(voices):
        cmd += ["-i", p]
        ms = int(at * 1000)
        filt.append(f"[{n_in}:a]aresample=48000,volume={ep.get('vo_gain_db', 0)}dB,"
                    f"adelay={ms}|{ms}[vo{k}]")
        vlab.append(f"[vo{k}]")
        n_in += 1
    slab = []
    for k, (p, at, g) in enumerate(sfx):
        cmd += ["-i", p]
        ms = int(at * 1000)
        filt.append(f"[{n_in}:a]aresample=48000,volume={g}dB,adelay={ms}|{ms}[sx{k}]")
        slab.append(f"[sx{k}]")
        n_in += 1
    mix = []
    if vlab:
        filt.append("".join(vlab) + f"amix=inputs={len(vlab)}:normalize=0:duration=longest[vox]")
    if music:
        cmd += ["-i", music]
        g = ep.get("music_gain_db", -3 if vlab else 0)
        filt.append(f"[{n_in}:a]aresample=48000,volume={g}dB,apad,atrim=0:{T},"
                    f"afade=t=out:st={max(0, T - 1.5)}:d=1.5[mus]")
        n_in += 1
        if vlab:
            filt.append("[vox]asplit=2[vox1][vox2]")
            filt.append("[mus][vox2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[musd]")
            mix += ["[musd]", "[vox1]"]
        else:
            mix.append("[mus]")
    elif vlab:
        mix.append("[vox]")
    mix += slab
    if mix:
        filt.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,apad,"
                    f"atrim=0:{T},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
        amap = "[a]"
    else:
        cmd += ["-f", "lavfi", "-t", str(T), "-i", "anullsrc=r=48000:cl=stereo"]
        amap = f"{n_in}:a"
        n_in += 1
    cmd += ["-filter_complex", ";".join(filt), "-map", "[v]", "-map", amap,
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-r", str(fps), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            "-t", str(T), out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last_sig, last_bytes = None, None
    try:
        for f in range(nframes):
            t = round(f / fps, 6)
            items = frame_items(r, ep, t)
            sig = tuple((k, x, y, round(a, 2)) for k, _, x, y, a in items)
            if sig != last_sig:
                last_bytes = r.compose(items).tobytes()
                last_sig = sig
            proc.stdin.write(last_bytes)
    except BrokenPipeError:
        # ffmpeg stopped reading early; its exit code below reports why.
        pass
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit("ffmpeg failed (see the error above)")
    sheet = os.path.splitext(out)[0] + ".sheet.jpg"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", out, "-vf",
                    f"fps=24/{T},scale=240:-2,tile=8x3:padding=4", "-frames:v", "1", sheet])
    mb = os.path.getsize(out) / 1e6
    print(f"wrote {out} ({T:.1f}s, {mb:.1f} MB) and {sheet}")


def stills(ep, base, times, outdir, scale, zone="reels", show_zone=False, force=False):
    r = Renderer(ep, base, zone)
    paths = [os.path.join(outdir, f"still_{t:06.2f}.png") for t in times]
    taken = [p for p in paths if os.path.exists(p)]
    if taken and not force:
        sys.exit(f"{len(taken)} still(s) already exist, for example {taken[0]}: pass --force to replace them "
                 f"or --out for another folder")
    os.makedirs(outdir, exist_ok=True)
    for t, p in zip(times, paths):
        plate = Image.new("RGBA", (r.W, r.H), (58, 63, 71, 255))
        plate.alpha_composite(r.compose(frame_items(r, ep, t)))
        if show_zone and r.zone:
            (x0, y0, x1, y1), (cx, cy) = r.zone
            over = Image.new("RGBA", plate.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(over)
            w = max(2, r.px(3))
            d.rectangle([x0, y0, x1, y1], outline=(255, 64, 64, 220), width=w)
            d.rectangle([cx, cy, r.W, r.H], fill=(255, 64, 64, 60))
            plate.alpha_composite(over)
        im = plate.convert("RGB")
        if scale != 1:
            im = im.resize((int(r.W * scale), int(r.H * scale)), Image.LANCZOS)
        im.save(p)
        print("wrote", p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 usage="build.py EPISODE.json [--plan | --stills T1,T2 | --preview] [options]")
    ap.add_argument("episode", help="the episode file (JSON); its paths are relative to it")
    ap.add_argument("--out", help="output file (build, preview) or folder (stills)")
    ap.add_argument("--plan", action="store_true", help="print the resolved timeline and stop")
    ap.add_argument("--preview", action="store_true", help="text-only animatic over grey, no clips")
    ap.add_argument("--stills", help="comma-separated seconds to render as PNGs of the text layer")
    ap.add_argument("--scale", type=float, default=0.5, help="still size factor (default 0.5)")
    ap.add_argument("--zone", default="reels", choices=sorted(ZONES) + ["none"],
                    help="text safe zone to check (default reels)")
    ap.add_argument("--show-zone", action="store_true", help="draw the safe zone on stills")
    ap.add_argument("--force", action="store_true", help="replace outputs that already exist")
    a = ap.parse_args()
    if not os.path.isfile(a.episode):
        ap.error(f"no such episode file: {a.episode}")
    base = os.path.dirname(os.path.abspath(a.episode))
    with open(a.episode) as fh:
        ep = resolve(json.load(fh), base)
    stem = os.path.splitext(os.path.abspath(a.episode))[0]
    zone = None if a.zone == "none" else a.zone
    if a.plan:
        plan(ep)
    elif a.stills:
        times = [float(x) for x in a.stills.split(",") if x.strip()]
        stills(ep, base, times, a.out or stem + "_stills", a.scale, zone, a.show_zone, a.force)
    else:
        out = os.path.abspath(a.out or stem + ("_preview.mp4" if a.preview else ".mp4"))
        sheet = os.path.splitext(out)[0] + ".sheet.jpg"
        read = {os.path.realpath(p) for p in inputs(ep, base) + [os.path.abspath(a.episode)]}
        clash = [p for p in (out, sheet) if os.path.realpath(p) in read]
        if clash:
            sys.exit(f"{clash[0]} is one of the episode's own files: choose another --out "
                     "(--force never replaces an input)")
        taken = [p for p in (out, sheet) if os.path.exists(p)]
        if taken and not a.force:
            sys.exit(f"{taken[0]} already exists: pass --force to replace it, or --out for a new name")
        plan(ep)
        build(ep, base, out, a.preview, zone)


if __name__ == "__main__":
    main()
