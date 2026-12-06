"""Bake the epigraph into real character-prefix frames for GitHub image embeds."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parents[1] / "assets"
ZH = "我把靠窗的位置，留给好奇心。"
EN = "I save the window seat for curiosity."
WIDTH, HEIGHT, DENSITY = 452, 58, 2
COLORS = {"light": "#28534e", "dark": "#c3e2d6"}


def timeline():
    # A blank interval separates the languages. Spaces and punctuation get a beat too.
    for sentence, type_ms, erase_ms in ((ZH, 160, 62), (EN, 125, 42)):
        yield sentence, 0, True, 250
        for length in range(1, len(sentence)+1):
            yield sentence, length, True, type_ms
        for caret, ms in ((False, 400), (True, 520), (False, 400)):
            yield sentence, len(sentence), caret, ms
        for length in range(len(sentence)-1, -1, -1):
            yield sentence, length, True, erase_ms
        yield sentence, 0, False, 230


def prefix_frame(sentence, length, caret, font, color):
    canvas = Image.new("RGBA", (WIDTH*DENSITY, HEIGHT*DENSITY))
    pen = ImageDraw.Draw(canvas)
    x = (canvas.width - font.getlength(sentence)) / 2
    baseline = 37*DENSITY
    prefix = sentence[:length]
    pen.text((x, baseline), prefix, anchor="ls", font=font, fill=color)
    if caret:
        cx = round(x + font.getlength(prefix)) + DENSITY
        pen.rectangle((cx, baseline-21*DENSITY, cx+2*DENSITY-1, baseline+2*DENSITY), fill=color)
    return canvas


def render(chinese_font, latin_font):
    fonts = {
        ZH: ImageFont.truetype(chinese_font, 26*DENSITY),
        EN: ImageFont.truetype(latin_font, 21*DENSITY),
    }
    cues = list(timeline())
    for theme, color in COLORS.items():
        frames = [prefix_frame(s, n, caret, fonts[s], color) for s, n, caret, _ in cues]
        frames[0].save(ASSETS / f"seat-typing-{theme}.webp", save_all=True,
                       append_images=frames[1:], duration=[c[3] for c in cues],
                       lossless=True, method=4, loop=0, background=(0, 0, 0, 0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chinese-font", default="C:/Windows/Fonts/msyhbd.ttc")
    parser.add_argument("--latin-font", default="C:/Windows/Fonts/consolab.ttf")
    args = parser.parse_args()
    render(args.chinese_font, args.latin_font)
