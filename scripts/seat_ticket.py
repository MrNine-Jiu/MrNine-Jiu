"""Printed artwork for the wide and compact window-seat tickets."""

from PIL import Image, ImageDraw, ImageFont

DENSITY = 2
PAPER = {
    "light": ("#faf6ed", "#d8cdb6", "#31544e", "#6b6757"),
    "dark": ("#1c302f", "#52605a", "#e1eee4", "#c3c1aa"),
}


def ticket_background(compact, theme, chinese_font, latin_font):
    paper, edge, _, secondary = PAPER[theme]
    width, height = (360, 104) if compact else (812, 110)
    image = Image.new("RGBA", (width * DENSITY, height * DENSITY))
    pen = ImageDraw.Draw(image)

    def coords(points):
        return tuple(round(c * DENSITY) for c in points)

    def box(bounds, color, radius=0, outline=None):
        pen.rounded_rectangle(coords(bounds), radius * DENSITY, fill=color,
                              outline=outline, width=DENSITY)

    def line(points, color, weight=1):
        pen.line(coords(points), fill=color, width=round(DENSITY * weight), joint="curve")

    def circle(bounds, color):
        pen.ellipse(coords(bounds), fill=color)

    def text(x, y, value, font, color, anchor="mm"):
        pen.text(coords((x, y)), value, font=font, anchor=anchor, fill=color)

    box((1, 1, width-1, height-1), paper, 7, edge)
    if not compact:
        # A carriage window, drawn as a tiny three-colour travel print.
        box((2, 2, 135, height-2), "#254a46", 6)
        box((124, 2, 138, height-2), "#254a46")
        box((18, 16, 119, 91), "#29433f", 15, "#b4ada0")
        box((24, 22, 113, 84), "#eacb98", 11)
        circle((79, 28, 94, 43), "#fff3c5")
        line((36, 35, 56, 35), "#fff0c9", 1.25)
        line((47, 39, 62, 39), "#fff0c9")
        for points, color in [
            ((25, 62, 42, 54, 58, 56, 77, 44, 96, 51, 112, 45, 112, 73, 25, 73), "#839e8e"),
            ((25, 66, 46, 61, 63, 63, 77, 57, 91, 56, 112, 51, 112, 73, 25, 73), "#577c70"),
            ((25, 70, 44, 65, 55, 68, 72, 66, 92, 61, 112, 64, 112, 74, 25, 74), "#375952"),
        ]:
            pen.polygon(coords(points), fill=color)
        box((25, 74, 112, 80), "#49665d", 2)
        line((25, 72, 112, 72), "#e7c997", 2)
        line((69, 22, 69, 72), "#42584d", 2)
        line((17, 91, 120, 91), "#d9b982", 2)
        for y in range(9, height-5, 8):
            line((661, y, 661, y+3), edge)
        for y in (0, height):
            circle((655, y-6, 667, y+6), (0, 0, 0, 0))
        signature = ImageFont.truetype(latin_font, 12 * DENSITY)
        text(400, 83, "@MrNine-Jiu", signature, secondary)
        line((325, 83, 351, 83), edge)
        line((449, 83, 475, 83), edge)
    else:
        for x in (0, width):
            circle((x-5, 44, x+5, 54), (0, 0, 0, 0))

    # Each interest has its own printed pictogram and a muted spot colour.
    font = ImageFont.truetype(chinese_font, 14 * DENSITY)
    labels = (("3D 建模", "#285b55"), ("小游戏", "#924a37"), ("交互网页", "#405c74"))
    for i, (label, color) in enumerate(labels):
        x, y = ((22 + 108*i, 69) if compact else (683, 14 + 30*i))
        box((x, y, x+99, y+23), color, 5)
        fg = "#fff7e7"
        if i == 0:
            line((x+8,y+9,x+14,y+5,x+20,y+9,x+20,y+15,x+14,y+19,x+8,y+15,x+8,y+9,
                  x+14,y+12,x+20,y+9), fg)
            line((x+14,y+12,x+14,y+19), fg)
        elif i == 1:
            box((x+6,y+7,x+23,y+16), None, 3, fg)
            line((x+9,y+11.5,x+14,y+11.5), fg)
            line((x+11.5,y+9,x+11.5,y+14), fg)
            circle((x+18,y+10,x+20,y+12), fg)
        else:
            box((x+6,y+5,x+22,y+17), None, 2, fg)
            line((x+7,y+9,x+21,y+9), fg)
            line((x+11,y+20,x+17,y+20), fg)
        line((x+29,y+5,x+29,y+18), "#c8c5a8")
        text(x+63, y+11, label, font, fg)
    return image
