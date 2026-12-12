#!/usr/bin/env python3
"""Render captured viewport frames at 12 fps, or make an offline flipbook."""
import argparse
from html import escape
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from build_report import CSS, data_png, evidence_path, png_dimensions, read_report

FPS = 12
PAGE = "#F5F3EE"
READOUT = 72


def frames(report, path):
    out = []
    seen = set()
    for frame in report.get("frames", []):
        width = frame.get("width")
        image = evidence_path(path, frame.get("file"))
        if not isinstance(width, int) or isinstance(width, bool) or not 0 < width <= 8192 or image is None:
            raise ValueError("Capture manifest contains an invalid width or local PNG path.")
        if width in seen:
            raise ValueError(f"Duplicate capture at {width} px.")
        out.append((width, image))
        seen.add(width)
    if not out:
        raise ValueError("No captured frames. Run sweep.mjs with --capture-frames, then rerun this command.")
    return sorted(out, reverse=True)


def transform(run, captures, canvas):
    """Find one shared scale for all widths so the viewport visibly shrinks."""
    ref_height = run.get("height")
    w, h = canvas
    if not isinstance(ref_height, int) or isinstance(ref_height, bool) or ref_height < 1:
        raise ValueError("The run must record the viewport height.")
    ratios = [png_dimensions(p)[0] / width for width, p in captures]
    for (width, p), dpr in zip(captures, ratios):
        px_w, px_h = png_dimensions(p)
        if not (2 <= px_w <= 16384 and 2 <= px_h <= 16384):
            raise ValueError(f"PNG dimensions out of bounds at {width} px.")
        if abs(dpr - ratios[0]) > 0.015 or abs(ref_height * dpr - px_h) > 2:
            raise ValueError(f"Capture at {width} px is not a matching viewport screenshot.")
    # Widths requested in the sweep, rather than frame bounds, stabilize sparse comparisons.
    maximum = max([width for width, _ in captures] + [n for n in run.get("widths", []) if isinstance(n, int)])
    scale = min((w - 40) / maximum, (h - READOUT - 22) / ref_height) / ratios[0]
    return scale, maximum


def ass_time(index):
    # ASS timestamps are centiseconds; round down so a label starts before its frame PTS.
    hundredths = index * 100 // FPS
    s, cs = divmod(hundredths, 100)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


def subtitles(captures, canvas):
    w, h = canvas
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Readout,DejaVu Sans Mono,28,&H00261812,&H00261812,&H00EEF3F5,&H00EEF3F5,0,0,0,0,100,100,0,0,3,0,0,9,16,24,18,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    return header + "\n".join(
        f"Dialogue: 0,{ass_time(i)},{ass_time(i + 1)},Readout,,0,0,0,,{width} px"
        for i, (width, _) in enumerate(captures)
    ) + "\n"


def video(ffmpeg, captures, canvas, scale, out):
    w, h = canvas
    with tempfile.TemporaryDirectory(prefix="squeeze-frames-") as tmp:
        directory = Path(tmp)
        for i, (_, source) in enumerate(captures):
            dest = directory / f"frame-{i:06d}.png"
            try:
                os.link(source, dest)
            except OSError:
                shutil.copyfile(source, dest)
        (directory / "widths.ass").write_text(subtitles(captures, canvas), encoding="utf-8")
        executable = Path(ffmpeg).resolve()
        # Filters reinitialise for variable input widths. Output canvas and input PTS never change.
        vf = f"scale=trunc(iw*{scale:.10f}/2)*2:trunc(ih*{scale:.10f}/2)*2:flags=lanczos,"
        vf += f"pad={w}:{h}:(ow-iw)/2:{READOUT}:color={PAGE},ass=widths.ass,setsar=1,format=yuv420p"
        command = [
            str(executable), "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-filter_threads", "1", "-framerate", str(FPS), "-i", "frame-%06d.png",
            "-vf", vf, "-an", "-c:v", "libx264", "-crf", "19", "-preset", "fast",
            "-fps_mode", "passthrough", "-movflags", "+faststart", "sweep.mp4",
        ]
        attempt = subprocess.run(command, cwd=directory, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        if attempt.returncode or not (directory / "sweep.mp4").is_file():
            raise RuntimeError(attempt.stderr.strip().splitlines()[0] if attempt.stderr.strip() else "empty FFmpeg output")
        shutil.copyfile(directory / "sweep.mp4", out)


def flipbook(run, captures, maximum, out):
    # Data are escaped into script text as JSON with all active angle brackets removed.
    payload = json.dumps([[width, data_png(path)] for width, path in captures]).replace("<", "\\u003c")
    html = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>squeeze sweep flipbook</title>
<style>{CSS}
.stage{{min-height:18rem;border:1px solid #8a93a6;padding:1rem;text-align:center}}
.stage img{{display:block;margin:auto}}output{{font:1.15rem ui-monospace,monospace}}</style>
<main><h1>squeeze sweep flipbook</h1><p>{escape(str(run.get("url","page")))}</p>
<p>Captured widths only. Playback advances one captured frame at a time, at 12 fps.</p>
<nav aria-label="Flipbook controls">
<button type="button" id="play">Play</button><label for="slider">Frame</label>
<input id="slider" type="range" min="0" max="{len(captures)-1}" value="0"><output id="readout" for="slider"></output>
</nav><div class="stage"><img id="frame" alt="Captured page viewport"></div>
<script type="application/json" id="data">{payload}</script>
<script>
const d=JSON.parse(document.getElementById('data').textContent), play=document.querySelector('#play');
const s=document.querySelector('#slider'), r=document.querySelector('#readout'), image=document.querySelector('#frame');
let timer;
function frame(n){{s.value=n;const [w,src]=d[n];r.value=w+' px';image.src=src;image.style.width=(100*w/{maximum})+'%';image.alt='Captured page at '+w+' px';}}
function stop(){{clearInterval(timer);timer=null;play.textContent='Play';}}
s.addEventListener('input',()=>{{stop();frame(+s.value);}});
play.addEventListener('click',()=>{{if(timer){{stop();return;}}if(+s.value===d.length-1)frame(0);
play.textContent='Pause';timer=setInterval(()=>{{const i=+s.value+1;if(i===d.length)stop();else frame(i);}},1000/{FPS});}});
frame(0);
</script></main></html>"""
    out.write_text(html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("--out", type=Path, default=Path("."))
    parser.add_argument("--canvas", nargs=2, type=int, default=(1920, 1080), metavar=("WIDTH", "HEIGHT"))
    parser.add_argument("--flipbook", action="store_true", help="Skip FFmpeg and write the offline flipbook")
    args = parser.parse_args()
    try:
        if any(x % 2 or not 240 <= x <= 4096 for x in args.canvas):
            raise ValueError("Canvas dimensions must be even integers between 240 and 4096.")
        run = read_report(args.before)
        captures = frames(run, args.before)
        scale, maximum = transform(run, captures, args.canvas)
        args.out.mkdir(parents=True, exist_ok=True)
        ffmpeg = shutil.which("ffmpeg")
        if ffmpeg and not args.flipbook:
            dest = args.out / "squeeze-sweep.mp4"
            try:
                video(ffmpeg, captures, args.canvas, scale, dest)
                print(dest)
                return
            except (OSError, RuntimeError) as exc:
                print(f"FFmpeg could not produce the MP4 ({exc}); using the HTML flipbook.", file=sys.stderr)
        dest = args.out / "squeeze-sweep.html"
        flipbook(run, captures, maximum, dest)
        print(dest)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
