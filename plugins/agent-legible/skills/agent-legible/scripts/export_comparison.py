#!/usr/bin/env python3
"""Optional FFmpeg wrapper to build a side-by-side Before vs After video/GIF."""

from __future__ import annotations

import argparse
import pathlib
import shutil
import subprocess
import sys


def probe_duration(ffmpeg_bin: str, video_path: pathlib.Path) -> float:
    ffprobe_bin = shutil.which("ffprobe")
    if ffprobe_bin:
        res = subprocess.run(
            [
                ffprobe_bin, "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", str(video_path),
            ],
            capture_output=True, text=True, check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return float(res.stdout.strip())
    return 0.0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", required=True, help="Path to before.webm")
    parser.add_argument("--after", required=True, help="Path to after.webm")
    parser.add_argument("--out", default="before-vs-after.mp4", help="Output .mp4 or .gif path")
    parser.add_argument("--width", type=int, default=640, help="Per-side video width")
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("ffmpeg not found on PATH; skipping split-screen video export.", file=sys.stderr)
        return 1

    before_path = pathlib.Path(args.before)
    after_path = pathlib.Path(args.after)
    if not before_path.is_file() or not after_path.is_file():
        print("Both --before and --after video files must exist.", file=sys.stderr)
        return 1

    dur_b = probe_duration(ffmpeg, before_path)
    dur_a = probe_duration(ffmpeg, after_path)
    max_dur = max(dur_b, dur_a, 1.0)
    pad_b = max(0.0, max_dur - dur_b)
    pad_a = max(0.0, max_dur - dur_a)

    w = args.width
    filter_complex = (
        f"[0:v]scale={w}:-2,tpad=stop_mode=clone:stop_duration={pad_b:.2f},"
        f"pad=iw:ih+44:0:44:color=#231e16[v0];"
        f"[1:v]scale={w}:-2,tpad=stop_mode=clone:stop_duration={pad_a:.2f},"
        f"pad=iw:ih+44:0:44:color=#231e16[v1];"
        f"[v0][v1]hstack=inputs=2[v]"
    )

    out_path = pathlib.Path(args.out)
    cmd = [
        ffmpeg, "-y",
        "-i", str(before_path),
        "-i", str(after_path),
        "-filter_complex", filter_complex,
        "-map", "[v]",
    ]
    if out_path.suffix.lower() == ".gif":
        cmd.extend(["-r", "12", str(out_path)])
    else:
        cmd.extend(["-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_path)])

    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        print(res.stderr, file=sys.stderr)
        return res.returncode
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
