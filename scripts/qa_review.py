#!/usr/bin/env python3
"""Post-render QA review for realistic-3d-explainers.
Checks final MP4 streams, black frames, loudness, and builds build/sheet_qa.jpg
without requiring ffmpeg libfreetype/drawtext.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

def run(cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

def main():
    ap = argparse.ArgumentParser(description="Post-render QA review for final video")
    ap.add_argument("project", help="Project directory")
    ap.add_argument("--frames", type=int, default=12, help="Number of frames to sample (default 12)")
    args = ap.parse_args()

    proj = Path(args.project).resolve()
    target = proj / "final_small.mp4"
    if not target.exists():
        target = proj / "final.mp4"
    if not target.exists():
        print(f"ERROR: No final.mp4 or final_small.mp4 found in {proj}", file=sys.stderr)
        sys.exit(1)

    build_dir = proj / "build"
    build_dir.mkdir(parents=True, exist_ok=True)

    # 1. Probe metadata
    probe = run([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(target)
    ])
    if probe.returncode != 0:
        print("ERROR: ffprobe failed:", probe.stderr, file=sys.stderr)
        sys.exit(1)
    info = json.loads(probe.stdout)
    fmt = info.get("format", {})
    dur = float(fmt.get("duration", 0))
    size_mb = os.path.getsize(target) / (1024 * 1024)
    v_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)

    print(f"File: {target.name} ({size_mb:.2f} MB, {dur:.2f} s)")
    if v_stream:
        print(f"Video: {v_stream.get('width')}x{v_stream.get('height')} @ {v_stream.get('r_frame_rate')} ({v_stream.get('codec_name')})")
    else:
        print("WARNING: No video stream found!")
    if a_stream:
        print(f"Audio: {a_stream.get('sample_rate')} Hz, {a_stream.get('channels')} ch ({a_stream.get('codec_name')})")
    else:
        print("WARNING: No audio stream found!")

    # 2. Check black frames (excluding first/last 0.6s fade-in/fade-out)
    bd = run([
        "ffmpeg", "-i", str(target), "-vf", "blackdetect=d=0.15:pix_th=0.08", "-an", "-f", "null", "-"
    ])
    blacks = []
    for m in re.finditer(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", bd.stderr):
        s, e, d = float(m.group(1)), float(m.group(2)), float(m.group(3))
        if s > 0.6 and e < max(0, dur - 0.6):
            blacks.append((s, e, d))
    if blacks:
        print(f"WARNING: Detected {len(blacks)} mid-video black segment(s): {blacks}")
    else:
        print("Black frames: 0 mid-video black segments detected.")

    # 3. Check audio loudness (volumedetect)
    if a_stream:
        vd = run(["ffmpeg", "-i", str(target), "-af", "volumedetect", "-vn", "-f", "null", "-"])
        mean_m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", vd.stderr)
        max_m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", vd.stderr)
        mean_v = mean_m.group(1) if mean_m else "?"
        max_v = max_m.group(1) if max_m else "?"
        print(f"Audio levels: mean={mean_v} dB, max={max_v} dB")

    # 4. Sample frames and build build/sheet_qa.jpg using Pillow
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("NOTE: Pillow not installed; skipping sheet_qa.jpg generation.")
        return

    with tempfile.TemporaryDirectory() as tmp:
        n = max(1, args.frames)
        step = dur / (n + 1)
        imgs = []
        times = []
        for idx in range(1, n + 1):
            t = idx * step
            out_jpg = os.path.join(tmp, f"f_{idx:02d}.jpg")
            r = run([
                "ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(target),
                "-frames:v", "1", "-vf", "scale=640:-1", "-q:v", "3", out_jpg
            ])
            if r.returncode == 0 and os.path.exists(out_jpg):
                imgs.append(Image.open(out_jpg).copy())
                times.append(t)

        if imgs:
            w, h = imgs[0].size
            cols = 3
            rows = (len(imgs) + cols - 1) // cols
            sheet = Image.new("RGB", (w * cols, h * rows), (15, 15, 18))
            draw = ImageDraw.Draw(sheet)
            for idx, (im, t) in enumerate(zip(imgs, times)):
                x = (idx % cols) * w
                y = (idx // cols) * h
                sheet.paste(im, (x, y))
                draw.rectangle([x + 8, y + 8, x + 82, y + 28], fill=(0, 0, 0))
                draw.text((x + 14, y + 12), f"{t:.2f} s", fill=(255, 220, 120))
            out_sheet = build_dir / "sheet_qa.jpg"
            sheet.save(out_sheet, quality=90)
            print(f"QA sheet -> {out_sheet} ({len(imgs)} frames)")

if __name__ == "__main__":
    main()
