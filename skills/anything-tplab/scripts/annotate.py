"""Crop raw GUI captures and draw numbered marks in the PAGE-5 colours (author tool).

usage:  python annotate.py SPEC.json RAW_DIR OUT_DIR
needs:  pip install pillow

SPEC.json maps each output picture to its raw capture, crop box, marks and width:

  {"s32_dims": {"raw": "03_dims", "crop": [680, 110, 1560, 560], "width": 960,
                "marks": [{"box": [1272, 452, 1538, 526], "badge": "1", "kind": "you"},
                          {"box": [1272, 359, 1536, 434], "badge": "2", "kind": "tool"}]}}

- Coordinates are pixels of the raw PNG, top-left origin. Measure them on the real capture:
  display scaling makes the capture larger or smaller than the window size the tool reports.
- kind "you" (orange): the control the learner clicks or types into. kind "tool" (cyan):
  what the tool changes in reply. "shape": "circle" rings a point (an origin dot).
- "badge" is the step-order number (or "!" for a value to look at); "" draws no badge.
  "badge_at": "left" or "right" puts it beside the box instead of on its corner (use it when the
  corner would cover a label); a badge is always kept inside the crop.
Reads RAW_DIR/<raw>.png, writes OUT_DIR/<name>.png, prints each name with its size.
Exit codes (VERIFY-14): 0 PASS, 1 FAIL (a mark outside its picture), 2 ENV ERROR or usage.
"""
import json
import os
import sys

YOU, TOOL = (245, 166, 35), (64, 210, 255)  # the page's --you and --tool (studio theme)


def font(size):
    from PIL import ImageFont
    for name in ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def render(raw_path, out_path, crop, marks, width):
    from PIL import Image, ImageDraw
    im = Image.open(raw_path).convert("RGB")
    over = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d, f = ImageDraw.Draw(over), font(22)
    for mark in marks:
        x0, y0, x1, y1 = mark["box"]
        if not (crop[0] <= x0 < x1 <= crop[2] and crop[1] <= y0 < y1 <= crop[3]):
            raise ValueError("mark %s lies outside the crop %s" % (mark["box"], crop))
        colour = YOU if mark.get("kind", "you") == "you" else TOOL
        if mark.get("shape") == "circle":
            d.ellipse((x0, y0, x1, y1), outline=colour + (255,), width=4)
        else:
            d.rounded_rectangle((x0 - 3, y0 - 3, x1 + 3, y1 + 3), radius=7, outline=colour + (255,), width=4)
            d.rounded_rectangle((x0, y0, x1, y1), radius=5, fill=colour + (28,))
        text = mark.get("badge", "")
        if text:
            r, cx, cy = 17, x0 - 3, y0 - 3
            if mark.get("badge_at") == "left":      # beside the box, so the label above it stays readable
                cx, cy = x0 - 3 - r - 4, (y0 + y1) // 2
            elif mark.get("badge_at") == "right":
                cx, cy = x1 + 3 + r + 4, (y0 + y1) // 2
            cx = min(max(cx, crop[0] + r + 2), crop[2] - r - 2)   # never clipped by the picture's edge
            cy = min(max(cy, crop[1] + r + 2), crop[3] - r - 2)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=colour + (255,), outline=(20, 20, 20, 255), width=3)
            d.text((cx - d.textlength(text, font=f) / 2, cy - 14), text, font=f, fill=(20, 20, 20, 255))
    im = Image.alpha_composite(im.convert("RGBA"), over).convert("RGB").crop(tuple(crop))
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(out_path, optimize=True)
    return im.size


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    spec_path, raw_dir, out_dir = argv
    try:
        import PIL  # noqa: F401
        spec = json.load(open(spec_path, encoding="utf-8"))
    except (ImportError, OSError, ValueError) as e:
        print("ENV ERROR: %s" % e)
        return 2
    os.makedirs(out_dir, exist_ok=True)
    for name, s in spec.items():
        raw = os.path.join(raw_dir, s["raw"] + ".png")
        if not os.path.isfile(raw):
            print("ENV ERROR: raw capture not found: %s" % raw)
            return 2
        try:
            size = render(raw, os.path.join(out_dir, name + ".png"), s["crop"], s.get("marks", []), s["width"])
        except ValueError as e:
            print("FAIL %s: %s" % (name, e))
            return 1
        print(name, "%dx%d" % size)
    print("ANNOTATE PASS: %d picture(s)" % len(spec))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
