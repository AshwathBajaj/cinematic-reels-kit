"""V2.3 overlays. Input is an unblurred BGR frame with headroom above the cast."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = Path(__file__).resolve().parents[3] / "fonts/Lato-Black.ttf"
LINES = (("Some memories hurt", "because only one", "of you remembers."),
         ("Has someone", "you loved", "forgotten you?"),
         ("Share this with", "someone you", "used to love."))


def overlay(frame, seconds, start=83.68, lines=LINES):
    """Use finished narration timing for start. Pass story-specific lines for new reels."""
    t = seconds - start
    if t < 0 or t >= 15.32:
        return frame
    index = 0 if t < 5.32 else 1 if t < 10.16 else 2
    h, w = frame.shape[:2]
    k = w / 720
    image = Image.fromarray(frame[:, :, ::-1])
    layer = Image.new("RGBA", image.size)
    draw = ImageDraw.Draw(layer)
    for i, line in enumerate(lines[index]):
        if index == 0:
            alpha = (t-.14*i)*4
        else:
            lo, hi = (5.37, 10.16) if index == 1 else (10.16, 15.32)
            alpha = min(t-lo, hi-t)*5
        opacity = round(255*max(0, min(alpha, 1)))
        y = round(k*((184+72*i) if index == 0 else (187+73*i)))
        size = round(k*(64 if index == 0 else 65))
        while size > 1:
            font = ImageFont.truetype(str(FONT), size)
            if draw.textlength(line, font=font) <= 660*k:
                break
            size -= 1
        for dy, color in [(round(4*k), (43,24,45)), (0, (255,208,74))]:
            draw.text((w//2, y+dy), line, font=font, anchor='mm', fill=(*color, opacity),
                      stroke_width=round(5*k), stroke_fill=(32,21,43,opacity))
    image.paste(layer, mask=layer.getchannel('A'))
    return np.array(image)[:, :, ::-1].copy()
