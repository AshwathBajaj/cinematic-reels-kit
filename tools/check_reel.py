#!/usr/bin/env python3
"""Final QA report for a finished reel (mp4).

Usage:  python tools/check_reel.py reel.mp4 [--config config/reel.config.json]
                                   [--caption-color ffd04a]

Needs ffmpeg/ffprobe on PATH and opencv + numpy (see requirements.txt).
Prints a short text report. Exit code 1 if any check FAILs.
Checks: resolution, length, audio loudness and peak, effective frame rate
(detects frames duplicated from a lower render fps), and caption position
(looks for pixels of the caption color, so it is advisory only).
"""
import shutil, argparse, json, re, subprocess, sys
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    if not shutil.which("ffprobe"):
        cap = cv2.VideoCapture(str(path))
        w,h,fps,total = [cap.get(k) for k in (3,4,5,7)]
        cap.release()
        if fps<=0:raise ValueError("Video unavailable")
        return int(w),int(h),fps,total/fps,"Audio:" in run(["ffmpeg","-hide_banner","-i",str(path)]).stderr
    out = run(["ffprobe", "-v", "error", "-print_format", "json",
               "-show_format", "-show_streams", str(path)]).stdout
    info = json.loads(out)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    has_audio = any(s["codec_type"] == "audio" for s in info["streams"])
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    fps = float(num) / float(den) if float(den) else 0.0
    return int(v["width"]), int(v["height"]), fps, float(info["format"]["duration"]), has_audio


def loudness(path):
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn",
             "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = p.stderr.split("Summary:")[-1]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", s)
    pk = re.search(r"Peak:\s+(-?[\d.]+) dBFS", s)
    return (float(i.group(1)) if i else None, float(pk.group(1)) if pk else None)


def scan_video(path, fps, color, zone_top, zone_bottom):
    cap = cv2.VideoCapture(str(path))
    prev, dup, total = None, 0, 0
    bad_caption, seen_caption = [], 0
    step = max(1, int(round(fps)))
    target = np.array([int(color[i:i + 2], 16) for i in (0, 2, 4)], dtype=int)  # RGB
    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        small = cv2.cvtColor(cv2.resize(frame, (72, 128), interpolation=cv2.INTER_AREA),
                             cv2.COLOR_BGR2GRAY).astype("f")
        if prev is not None:
            total += 1
            if float(np.abs(small - prev).mean()) < 0.35:
                dup += 1
        prev = small
        if idx % step == 0:
            h = frame.shape[0]
            rgb = frame[:, :, ::-1].astype(int)
            mask = (np.abs(rgb - target).max(axis=2) < 18)
            rows = np.where(mask.sum(axis=1) > 10)[0]
            if len(rows) > 12:
                seen_caption += 1
                top, bottom = rows.min() / h, rows.max() / h
                if top < zone_top or bottom > zone_bottom:
                    bad_caption.append((idx / fps, round(top, 2), round(bottom, 2)))
        idx += 1
    cap.release()
    return (dup / total if total else 0.0), bad_caption, seen_caption


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--pilot-seconds",type=float)
    ap.add_argument("--config", default=str(ROOT / "config" / "reel.config.json"))
    ap.add_argument("--caption-color", default="ffd04a")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    w, h, fps, dur, has_audio = probe(a.video)
    fails = 0

    def line(level, msg):
        nonlocal fails
        if level == "FAIL":
            fails += 1
        print(f"[{level}] {msg}")

    print(f"File: {a.video}")
    print(f"Size {w}x{h}, {fps:.2f} fps, {dur:.1f} s\n")

    mn, mx = cfg["length_seconds"]["min"], cfg["length_seconds"]["max"]
    if a.pilot_seconds is not None:
        line("PASS" if abs(dur-a.pilot_seconds)<=1/fps else "FAIL",f"Pilot duration {dur:.3f} s, requested {a.pilot_seconds} s")
    elif dur > mx:
        line("WARN", f"Length {dur:.0f} s is over {mx} s. Trim the setup.")
    elif dur < mn:
        line("WARN", f"Length {dur:.0f} s is under {mn} s. Check the story is complete.")
    else:
        line("PASS", f"Length {dur:.0f} s")

    if h < cfg["quality_gates"]["min_height"]:
        line("FAIL", f"Height {h}px is below {cfg['quality_gates']['min_height']}px")
    elif h < cfg["export"]["height"]:
        line("WARN", f"{w}x{h} exported. Upload 1080x1920 for better platform quality.")
    else:
        line("PASS", f"Resolution {w}x{h}")

    if not has_audio:
        line("FAIL", "No audio track")
    else:
        lufs, peak = loudness(a.video)
        tgt, tp = cfg["audio"]["target_lufs"], cfg["audio"]["true_peak_dbfs"]
        if lufs is None:
            line("WARN", "Could not measure loudness")
        else:
            level = "PASS" if abs(lufs - tgt) <= 1.5 else "WARN"
            line(level, f"Loudness {lufs:.1f} LUFS (target {tgt} +/- 1.5)")
        if peak is not None:
            level = "PASS" if peak <= -1.0 else "WARN"
            line(level, f"True peak {peak:.1f} dBFS (keep at or below -1.0)")

    zt, zb = cfg["safe_zone"]["top"], cfg["safe_zone"]["bottom"]
    dup_ratio, bad, seen = scan_video(a.video, fps, a.caption_color, zt, zb)
    eff = fps * (1 - dup_ratio)
    level = "PASS" if eff >= cfg["quality_gates"]["min_effective_fps"] else "WARN"
    line(level, f"Effective motion about {eff:.0f} fps ({dup_ratio:.0%} repeated frames). "
                f"Camera moves look choppy below about {cfg['quality_gates']['min_effective_fps']} fps.")

    if seen == 0:
        print("[INFO] No caption-colored text found (check --caption-color).")
    elif bad:
        first = ", ".join(f"{t:.0f}s" for t, _, _ in bad[:8])
        line("WARN", f"Caption-colored text outside {zt:.0%}-{zb:.0%} of the height in "
                     f"{len(bad)} of {seen} sampled seconds (first: {first}). Advisory: "
                     f"yellow clothes or props can also trigger this.")
    else:
        line("PASS", f"Caption-colored text stays within {zt:.0%}-{zb:.0%} of the height")

    print("\nNot checked automatically: cropped heads, props touching hands, story clarity. "
          "Use docs/pre-publish-checklist.md and tools/contact_sheet.py.")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
