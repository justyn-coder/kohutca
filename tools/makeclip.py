#!/usr/bin/env python3
"""Generate stand-in clips so the freeze-frame mechanic can be felt.

These are NOT her work. They are slow push-ins synthesised from archive
stills, purely so there is something moving to stop. Real footage replaces
them, at which point this script goes away.

The sandbox ffmpeg is Playwright's stripped build: VP8/WebM out, MJPEG in,
image2pipe only. So frames go in as piped JPEG.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "src"
OUT = ROOT / "assets" / "clips"
FF = Path("/opt/pw-browsers/ffmpeg-1011/ffmpeg-linux")

FPS = 24
SECONDS = 3.5
# Wide enough that a 2x push-in on a 3x-DPI phone is still real pixels,
# not upscale. This is the whole reason the zoom holds up.
WIDTH = 1280


def clip(name, drift=0.06, anchor=0.30):
    src = next((SRC / f"{name}{e}") for e in (".jpg", ".jpeg", ".png") if (SRC / f"{name}{e}").exists())
    im = Image.open(src).convert("RGB")
    w, h = im.size
    height = round(WIDTH * 9 / 16 / 2) * 2

    frames = round(FPS * SECONDS)
    blob = bytearray()
    for i in range(frames):
        t = i / (frames - 1)
        z = 1.0 + drift * t
        cw, ch = w / z, (w / z) * 9 / 16
        if ch > h:
            ch = h / z
            cw = ch * 16 / 9
        x = (w - cw) / 2
        y = min(max(0, (h - ch) * anchor), h - ch)
        f = im.crop((round(x), round(y), round(x + cw), round(y + ch)))
        f = f.resize((WIDTH, height), Image.LANCZOS)
        from io import BytesIO
        b = BytesIO()
        f.save(b, "JPEG", quality=93)
        blob += b.getvalue()

    OUT.mkdir(parents=True, exist_ok=True)
    dst = OUT / f"{name}.webm"
    p = subprocess.run(
        [str(FF), "-y", "-hide_banner", "-loglevel", "error",
         "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS),
         "-i", "pipe:0", "-c:v", "libvpx", "-b:v", "900k",
         "-auto-alt-ref", "0", "-an", str(dst)],
        input=bytes(blob), capture_output=True)
    if p.returncode:
        sys.exit(p.stderr.decode()[:400])
    print(f"{dst.name:26} {dst.stat().st_size/1024:7.0f} KB  {WIDTH}x{height}  {SECONDS}s")


if __name__ == "__main__":
    clip("christines96", drift=0.06, anchor=0.22)
    clip("christines11", drift=0.05, anchor=0.18)
    clip("christine_fall01", drift=0.07, anchor=0.20)
