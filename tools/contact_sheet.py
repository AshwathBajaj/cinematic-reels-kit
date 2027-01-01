#!/usr/bin/env python3
"""Make review contact sheets from a video, with safe-zone lines and timestamps.

Usage:  python tools/contact_sheet.py reel.mp4 [--every 4] [--cols 5] [--per-sheet 15]
                                      [--out sheets]

Review one image instead of dozens of frames. Red lines mark the caption safe
zone from config/reel.config.json. Needs opencv and numpy.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--every", type=float, default=4.0, help="seconds between frames")
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--per-sheet", type=int, default=15)
    ap.add_argument("--out", default="sheets")
    ap.add_argument("--config", default=str(ROOT / "config" / "reel.config.json"))
    a = ap.parse_args()

    zone = json.load(open(a.config))["safe_zone"]
    cap = cv2.VideoCapture(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    total = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    dur = total / fps
    tw, th = 216, 384
    tiles, t = [], 0.0
    while t < dur:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, frame = cap.read()
        if not ok:
            break
        tile = cv2.resize(frame, (tw, th), interpolation=cv2.INTER_AREA)
        for frac in (zone["top"], zone["bottom"]):
            y = int(frac * th)
            cv2.line(tile, (0, y), (tw, y), (0, 0, 255), 1)
        label = f"{int(t // 60)}:{int(t % 60):02d}"
        cv2.putText(tile, label, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 3)
        cv2.putText(tile, label, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
        tiles.append(tile)
        t += a.every
    cap.release()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    blank = np.zeros((th, tw, 3), "uint8")
    for n in range(0, len(tiles), a.per_sheet):
        chunk = tiles[n:n + a.per_sheet]
        while len(chunk) % a.cols:
            chunk.append(blank)
        rows = [np.hstack(chunk[i:i + a.cols]) for i in range(0, len(chunk), a.cols)]
        path = out / f"sheet_{n // a.per_sheet + 1:02d}.jpg"
        cv2.imwrite(str(path), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(path)


if __name__ == "__main__":
    main()
