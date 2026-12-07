"""Turn a folder of numbered PNG frames into an optimised GIF with ffmpeg.

    python frames_to_gif.py FRAMES_DIR OUT.gif [--crop L,T,R,B] [--width 960] [--fps 10]
                            [--in-fps 10] [--colors 128] [--max-mb 5] [--sheet sheet.png]

--crop trims margins in pixels (left, top, right, bottom), e.g. to drop a frameless window's edge.
--in-fps is the rate the frames were recorded at. --sheet also writes a contact sheet to inspect.
Needs ffmpeg on PATH and Pillow.
"""
import argparse
import glob
import os
import subprocess
import sys
import tempfile

from PIL import Image


def main():
    p = argparse.ArgumentParser()
    p.add_argument("frames")
    p.add_argument("out")
    p.add_argument("--crop", default="0,0,0,0")
    p.add_argument("--width", type=int, default=960)
    p.add_argument("--fps", type=int, default=10)
    p.add_argument("--in-fps", type=int, default=10)
    p.add_argument("--colors", type=int, default=128)
    p.add_argument("--max-mb", type=float, default=5)
    p.add_argument("--sheet")
    a = p.parse_args()

    files = sorted(glob.glob(os.path.join(a.frames, "*.png")))
    if not files:
        sys.exit("no PNG frames found")
    l, t, r, b = (int(v) for v in a.crop.split(","))

    with tempfile.TemporaryDirectory() as tmp:
        prepared = []
        size = None
        for i, f in enumerate(files):
            im = Image.open(f).convert("RGB")
            w, h = im.size
            im = im.crop((l, t, w - r, h - b))
            if size is None:
                size = (a.width, round(im.height * a.width / im.width))
            im = im.resize(size, Image.LANCZOS)  # every frame gets the first frame's size, ffmpeg needs that
            path = os.path.join(tmp, f"{i:04d}.png")
            im.save(path)
            prepared.append(path)
        vf = (f"fps={a.fps},split[a][b];[a]palettegen=max_colors={a.colors}[p];"
              "[b][p]paletteuse=dither=bayer:bayer_scale=4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.in_fps),
                        "-i", os.path.join(tmp, "%04d.png"), "-vf", vf, a.out], check=True)
        if a.sheet:
            step = max(1, len(prepared) // 12)
            thumbs = [Image.open(x).resize((400, 250)) for x in prepared[::step]]
            cols = 4
            rows = (len(thumbs) + cols - 1) // cols
            sheet = Image.new("RGB", (400 * cols, 250 * rows))
            for i, im in enumerate(thumbs):
                sheet.paste(im, ((i % cols) * 400, (i // cols) * 250))
            sheet.save(a.sheet)

    mb = os.path.getsize(a.out) / 1048576
    secs = len(files) / a.in_fps
    print(f"{a.out}: {mb:.2f} MB, {secs:.1f} s, {a.width}px wide")
    if mb > a.max_mb:
        print(f"WARNING: over {a.max_mb} MB. Lower --width, --fps or --colors, or shorten the clip.")


main()
