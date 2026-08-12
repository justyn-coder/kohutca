#!/usr/bin/env python3
"""Inline image derivatives into concept pages as data URIs.

Concept pages are published as Artifacts, which run under a CSP that blocks
every external host. So each page has to carry its own images.

Source pages use tokens:  {{img:christines96:wide}}
Modes:
  wide  -> 16:9 crop, 1280w   (cinema frame)
  thumb -> 16:9 crop, 560w    (index rows)
  tall  -> 9:16 crop, 900w    (full-bleed, matched to phone aspect)
Crops are anchored high, because these are faces.
"""
import base64
import io
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "src"
CONCEPTS = ROOT / "concepts"

MODES = {
    "wide": (16 / 9, 1280, 80),
    "thumb": (16 / 9, 560, 74),
    "tall": (9 / 16, 900, 82),
}

TOKEN = re.compile(r"\{\{img:([A-Za-z0-9_\-]+):(wide|thumb|tall)\}\}")
VIDTOKEN = re.compile(r"\{\{vid:([A-Za-z0-9_\-]+)\}\}")
CLIPS = ROOT / "assets" / "clips"


def find(name):
    for ext in (".jpg", ".jpeg", ".png"):
        p = SRC / f"{name}{ext}"
        if p.exists():
            return p
    raise SystemExit(f"missing source image: {name}")


def derive(name, mode):
    ratio, width, quality = MODES[mode]
    im = Image.open(find(name)).convert("RGB")
    w, h = im.size

    target_h = w / ratio
    if target_h <= h:
        # crop vertically, anchored high so faces survive
        top = min(max(0, (h - target_h) * 0.28), h - target_h)
        im = im.crop((0, round(top), w, round(top + target_h)))
    else:
        target_w = h * ratio
        left = (w - target_w) / 2
        im = im.crop((round(left), 0, round(left + target_w), h))

    if im.width > width:
        im = im.resize((width, round(width / ratio)), Image.LANCZOS)

    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return buf.getvalue()


def main():
    cache = {}
    total = 0
    for src in sorted(CONCEPTS.glob("*.src.html")):
        html = src.read_text()

        def sub(m):
            key = (m.group(1), m.group(2))
            if key not in cache:
                cache[key] = derive(*key)
            data = base64.b64encode(cache[key]).decode()
            return f"data:image/jpeg;base64,{data}"

        def subvid(m):
            p = CLIPS / f"{m.group(1)}.webm"
            if not p.exists():
                raise SystemExit(f"missing clip: {p}")
            data = base64.b64encode(p.read_bytes()).decode()
            return f"data:video/webm;base64,{data}"

        out_html = VIDTOKEN.sub(subvid, TOKEN.sub(sub, html))
        out = CONCEPTS / src.name.replace(".src.html", ".html")
        out.write_text(out_html)
        kb = len(out_html.encode()) / 1024
        total += kb
        print(f"{out.name:24} {kb:8.0f} KB")
    print(f"{'total':24} {total:8.0f} KB")


if __name__ == "__main__":
    sys.exit(main())
