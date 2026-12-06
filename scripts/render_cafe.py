"""Render the original café illustration as a looping 3:1 cinemagraph."""

from math import pi, sin
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ORIGINAL_SIZE = (2172, 724)
OUTPUT_SIZE = (1440, 480)
WALL_BOX = (70, 225, 984, 486)
FRAME_MS = 80
FRAMES = 125


def ease(value):
    value = np.clip(value, 0, 1)
    return value * value * (3 - 2 * value)


def pulse(t, times):
    """Interpolate short cues between quiet periods."""
    return float(np.interp(t, [k[0] for k in times], [k[1] for k in times], left=0, right=0))


def letter_mask(original):
    """Isolate the cream wordmark from the first painted banner at native resolution."""
    x0, y0, x1, y1 = WALL_BOX
    sw, sh = ORIGINAL_SIZE
    full = np.zeros((sh, sw), np.uint8)
    patch = original[y0:y1, x0:x1]
    r, g, b = patch.transpose(2, 0, 1)
    ink = (r > 195) & (g > 182) & (b > 130)
    # Exclude the flower heads below the last letter.
    ink[187:, 854:] = False
    _, labels, stats, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8))
    for index, (_, _, _, _, area) in enumerate(stats[1:], 1):
        if area > 95:
            full[y0:y1, x0:x1][labels == index] = 255
    return full


def title_layers(original):
    x0, y0, x1, y1 = WALL_BOX
    patch = original[y0:y1, x0:x1]
    full = letter_mask(original)
    inside = cv2.distanceTransform(full, cv2.DIST_L2, 5)
    outline = (1 - ease((inside - 2.8) / 2.2)) * (full / 255)
    # Blend the whole wall patch so the printed letters' soft shadows also disappear.
    py, px = np.indices(patch.shape[:2])
    edge = np.minimum.reduce((px, py, x1-x0-1-px, y1-y0-1-py))
    blend = ease(edge / 18)[..., None]
    wall = np.asarray(Image.open(ROOT / "scripts/art/sign-wall.webp").convert("RGB"))
    clean = original.copy()
    clean[y0:y1, x0:x1] = np.uint8(patch * (1 - blend) + wall * blend)
    resize = lambda a: cv2.resize(a, OUTPUT_SIZE, interpolation=cv2.INTER_AREA)
    return resize(clean), resize(original), resize(outline).astype(np.float32)


def leaf_weight(x, y, polygon, root_y, height):
    scale = OUTPUT_SIZE[0] / ORIGINAL_SIZE[0]
    mask = np.zeros(x.shape, np.uint8)
    cv2.fillPoly(mask, [np.round(np.array(polygon) * scale).astype(np.int32)], 255)
    mask = cv2.GaussianBlur(mask, (0, 0), 4) / 255
    return (mask * ease((root_y - y) / height)).astype(np.float32)


def render():
    original = np.asarray(Image.open(ASSETS / "cafe-still.webp").convert("RGB"))
    clean, painted, outline = title_layers(original)
    yy, xx = np.indices(clean.shape[:2], dtype=np.float32)
    scale = OUTPUT_SIZE[0] / ORIGINAL_SIZE[0]
    x, y = xx / scale, yy / scale

    def glow(cx, cy, rx, ry):
        return np.exp(-2 * (((x - cx) / rx)**2 + ((y - cy) / ry)**2))

    # Plant contours end at the soil line. Each plant bends around its own roots.
    flowers = leaf_weight(x, y, [(900,512),(931,427),(1008,429),(1053,401),(1092,416),(1109,506),(1075,554),(977,559)], 555, 115)
    ivy = leaf_weight(x, y, [(1074,534),(1137,508),(1183,529),(1220,548),(1252,598),(1238,627),(1151,605),(1096,604)], 610, 91)
    tree = leaf_weight(x, y, [(2010,403),(2050,352),(2074,326),(2121,347),(2154,247),(2172,247),(2172,555),(2082,570),(2050,480)], 566, 245)
    ear_l = glow(1662, 447, 20, 19) * ease((466-y)/16)
    ear_r = glow(1707, 440, 24, 22) * ease((462-y)/17)
    wall_light = .55*glow(995,155,63,22) + .58*glow(998,204,123,120)
    desk_light = .57*glow(1288,309,56,26) + .30*glow(1274,397,145,130)
    reflection = .13*glow(1268,671,194,33)
    frame_list = []
    for i in range(FRAMES):
        t = i * FRAME_MS / 1000
        phase = 2*pi*i/FRAMES
        wind = .74*sin(2*phase) + .26*sin(3*phase)
        delayed = .76*sin(2*phase-.5) + .24*sin(3*phase+.2)
        twitch = pulse(t, [(5.36,0),(5.52,1),(5.68,-.24),(5.92,0),(6.08,.42),(6.32,0)])
        left_twitch = pulse(t, [(5.44,0),(5.6,1),(5.84,0)])
        dx = 7.8*flowers*wind + 6.5*ivy*delayed + 11*tree*delayed + 8.2*ear_r*twitch - 4.8*ear_l*left_twitch
        dy = 1.7*flowers*wind + 2*ivy*delayed + 1.8*tree*delayed + 4.1*ear_r*twitch + 2.7*ear_l*left_twitch

        # Sweep along the original calligraphy: contour first, cream ink second.
        stroke = ease((t*1400 + 35 - x)/115)
        fill = ease(((t-.47)*900 + 120 - x)/210)
        visibility = np.maximum(stroke*outline*.92, fill) * (1-ease((t-9.04)/.85))
        signed = (clean + (painted.astype(np.float32) - clean)*visibility[..., None]).astype(np.uint8)
        scene = cv2.remap(signed, xx-scale*dx, yy-scale*dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        dim_wall = pulse(t, [(2.16,0),(2.40,.40),(2.56,.16),(2.72,.24),(3.04,0),(7.52,0),(7.76,.21),(8.08,0)])
        dim_desk = pulse(t, [(4.08,0),(4.32,.27),(4.72,0),(8.40,0),(8.64,.16),(9.04,0)])
        light = 1 - dim_wall*wall_light - dim_desk*(desk_light+reflection)
        frame_list.append(Image.fromarray(np.uint8(scene*light[..., None])))

    frame_list[0].save(ASSETS / "cafe-window.webp", save_all=True, append_images=frame_list[1:],
                       duration=FRAME_MS, loop=0, quality=86, method=3, minimize_size=False)


if __name__ == "__main__":
    render()
