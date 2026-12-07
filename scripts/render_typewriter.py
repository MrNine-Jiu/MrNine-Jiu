"""Bake the epigraph into real character-prefix frames for GitHub image embeds."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from seat_ticket import DENSITY, PAPER, ticket_background

ASSETS = Path(__file__).resolve().parents[1] / "assets"
ZH = "我把靠窗的位置，留给好奇心。"
EN = "I save the window seat for curiosity."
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


def draw_prefix(canvas, sentence, length, caret, font, color, center, baseline):
    pen = ImageDraw.Draw(canvas)
    x = center*DENSITY - font.getlength(sentence)/2
    baseline *= DENSITY
    prefix = sentence[:length]
    pen.text((x, baseline), prefix, anchor="ls", font=font, fill=color)
    if caret:
        cx = round(x + font.getlength(prefix)) + DENSITY
        pen.rectangle((cx, baseline-font.size*.82, cx+2*DENSITY-1, baseline+2*DENSITY), fill=color)


def render(chinese_font, latin_font):
    cues = list(timeline())
    for compact in (False, True):
        name = "small" if compact else "wide"
        center = 180 if compact else 400
        fonts = {ZH: ImageFont.truetype(chinese_font, (22 if compact else 26)*DENSITY),
                 EN: ImageFont.truetype(latin_font, (16 if compact else 20)*DENSITY)}
        for theme, (_, _, ink, _) in PAPER.items():
            base = ticket_background(compact, theme, chinese_font, latin_font)
            stem = f"seat-ticket-{name}-{theme}"
            still = base.copy()
            for sentence, baseline in ((ZH, 29 if compact else 41), (EN, 52 if compact else 66)):
                draw_prefix(still, sentence, len(sentence), False, fonts[sentence], ink, center, baseline)
            still.save(ASSETS / f"{stem}-still.webp", lossless=True)
            frames = []
            for sentence, n, caret, _ in cues:
                frame = base.copy()
                draw_prefix(frame, sentence, n, caret, fonts[sentence], ink, center, 44 if compact else 61)
                frames.append(frame)
            frames[0].save(ASSETS / f"{stem}.webp", save_all=True, append_images=frames[1:],
                           duration=[c[3] for c in cues], lossless=True, method=4, loop=0)


def render_motto(chinese_font):
    phrase = "专注探寻世间趣味，生存只是底色，并非目的。"
    font = ImageFont.truetype(chinese_font, 16 * DENSITY)
    width = round(font.getlength(phrase)) + 5 * DENSITY
    length = len(phrase)
    # Pause on the complete line, then erase back to the same left margin.
    cues = [(0, True, 240)]
    cues.extend((n, True, 145) for n in range(1, length + 1))
    cues.extend([(length, False, 520), (length, True, 520), (length, False, 520)])
    cues.extend((n, True, 52) for n in range(length - 1, -1, -1))
    cues.append((0, False, 260))

    for theme, color in COLORS.items():
        frames = []
        for count, caret, _ in cues:
            frame = Image.new("RGBA", (width, 26 * DENSITY))
            pen = ImageDraw.Draw(frame)
            prefix = phrase[:count]
            pen.text((0, 20 * DENSITY), prefix, anchor="ls", font=font, fill=color)
            if caret:
                x = round(font.getlength(prefix)) + DENSITY
                pen.rectangle((x, 5 * DENSITY, x + DENSITY - 1, 21 * DENSITY), fill=color)
            frames.append(frame)
        frames[0].save(ASSETS / f"motto-loop-{theme}.webp", save_all=True,
                       append_images=frames[1:], duration=[ms for _, _, ms in cues],
                       lossless=True, method=4, loop=0, background=(0, 0, 0, 0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chinese-font", default="C:/Windows/Fonts/msyhbd.ttc")
    parser.add_argument("--latin-font", default="C:/Windows/Fonts/consolab.ttf")
    args = parser.parse_args()
    render(args.chinese_font, args.latin_font)
    render_motto(args.chinese_font)
