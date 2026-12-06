"""Animate the original manga inks in local layers and bake them for the profile README."""
from math import tau
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ASSETS = Path(__file__).resolve().parents[1] / "assets"
ORIGINAL = (1774, 887)
OUT = (960, 480)
STEP_MS = 50
FRAMES = 160


def smooth(value):
    value = np.clip(value, 0, 1)
    return value * value * (3 - 2 * value)


class Hair:
    """A local warp pinned to the scalp. Coordinates are in original artwork pixels."""

    def __init__(self, base, box, section):
        x0, y0, x1, y1 = box
        self.box = np.s_[y0:y1, x0:x1]
        self.patch = base[self.box]
        self.v, self.u = np.indices(self.patch.shape, dtype=np.float32)
        x, y = self.u + x0, self.v + y0
        if section == "fringe":
            # In the left fan, the fine flight hairs, middle ribbons and lower locks
            # reach different distances from their roots. The cheek and hand stay pinned.
            free = smooth((994 - x) / 347) * smooth((y - 15) / 157)
            free *= smooth((x - 503) / 39) * smooth((664 - y) / 50)
            root = 1 - smooth((x - 897) / 60) * smooth((y - 461) / 55)
            free *= root
            self.dx = 40 * free
            self.dy = 18 * free
            self.phase = (994 - x) / 295 + (y - 265) / 183
        else:
            # Short nape locks follow the same gust later. Keep the ear, collar,
            # moon clip and panel border fixed.
            free = smooth((y - 438) / 172) * smooth((663 - y) / 26)
            free *= smooth((x - 1392) / 85) * smooth((1756 - x) / 62)
            self.dx = 22 * free
            self.dy = 9 * free
            self.phase = 1.4 + (y-470) / 125 + (x-1490) / 218

    def draw(self, canvas, t):
        # One long gust and two shorter ripples. Delayed tips lift and settle
        # along an arc; the source is sampled backwards as the ink travels left.
        wave = (0.50 + 0.27 * np.sin(t - self.phase)
                + 0.17 * np.sin(2*t - self.phase*.8)
                + 0.06 * np.sin(4*t - self.phase*1.4))
        lift = (0.48 + 0.31 * np.sin(t - self.phase - .7)
                + 0.21 * np.sin(3*t - self.phase - .4))
        canvas[self.box] = cv2.remap(self.patch, self.u + self.dx*wave,
                                     self.v + self.dy*lift, cv2.INTER_CUBIC,
                                     borderMode=cv2.BORDER_REPLICATE)


class Eyelid:
    """Two registered ink poses over a stationary eyeball; both lids meet at the closed lash."""

    def __init__(self, base, closed_art, polygon, landmarks):
        points = np.array(polygon, dtype=np.int32)
        x0, y0 = points.min(axis=0) - 4
        x1, y1 = points.max(axis=0) + 5
        self.box = np.s_[y0:y1, x0:x1]
        self.open = base[self.box]
        self.closed = closed_art[y0-209:y1-209, x0-968:x1-968]
        self.v, self.u = np.indices(self.open.shape, dtype=np.float32)
        mask = np.zeros(self.open.shape, np.uint8)
        cv2.fillPoly(mask, [points - [x0,y0]], 255)
        self.mask = cv2.GaussianBlur(mask, (0,0), 1.25).astype(np.float32) / 255
        # Columns give x, open upper lash, open lower rim, and the drawn closed lash.
        pts = np.array(landmarks)
        self.upper, self.lower, self.seam = [
            np.interp(x0+self.u, pts[:,0], col).astype(np.float32)-y0 for col in pts[:,1:].T
        ]

    def sample(self, picture, at, original):
        # Keep each boundary pinned outside a short band around its moving contour.
        influence = 1 - smooth(np.abs(self.v-at)/36)
        y = self.v + (original-at)*influence
        return cv2.remap(picture, self.u, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    def draw(self, canvas, closure):
        if closure <= 0:
            return
        upper = self.upper + closure*(self.seam-self.upper)
        lower = self.lower + closure*(self.seam-self.lower)
        changing_ink = smooth(closure/.64)
        lid = (self.sample(self.closed, upper, self.seam)*changing_ink
               + self.sample(self.open, upper, self.upper)*(1-changing_ink))
        cheek = self.sample(self.open, lower, self.lower)
        top = np.clip(upper-self.v+1.5, 0, 1)
        bottom = np.clip(self.v-lower+1.5, 0, 1)
        moving = self.open*(1-bottom) + cheek*bottom
        moving = moving*(1-top) + lid*top
        contact = smooth((closure-.74)/.26)
        moving = moving*(1-contact) + self.closed*contact
        canvas[self.box] = np.rint(self.open*(1-self.mask) + moving*self.mask).astype(np.uint8)


def blink(t):
    # A quick downstroke, a short closed pose and a gentler reopening.
    closure = 0.0
    for start in (1.10, 5.75):
        age = t - start
        if 0 <= age < .70:
            closure = float(smooth(age/.15) * (1 - smooth((age-.45)/.25)))
    return closure


class Manga:
    def __init__(self):
        image = Image.open(ASSETS / "paper-plane.webp")
        if image.size != ORIGINAL:
            raise ValueError("Update the hair and eyelid landmarks for the new panel size.")
        self.base = np.array(image.convert("L"))
        self.hair = [Hair(self.base, (485, 12, 1000, 669), "fringe"),
                     Hair(self.base, (1384, 428, 1760, 668), "nape")]
        closed_art = np.array(Image.open(ASSETS.parent / "scripts/art/manga-closed-eyes.webp").convert("L"))
        self.eyes = [
            Eyelid(self.base, closed_art,
                   [(977,332),(990,313),(1004,304),(1026,303),(1046,310),(1065,320),
                    (1080,335),(1078,357),(1049,369),(1023,384),(1009,390),(999,383),(993,356)],
                   [(979,331,331,332),(993,327,364,365),(1005,324,383,362),
                    (1015,319,381,359),(1030,320,370,355),(1047,323,362,347),
                    (1064,331,355,341),(1078,338,342,339)]),
            Eyelid(self.base, closed_art,
                   [(1150,274),(1162,247),(1181,229),(1207,222),(1233,224),(1262,228),
                    (1292,233),(1310,243),(1337,244),(1337,254),(1311,273),
                    (1280,291),(1240,308),(1195,320),(1177,323),(1167,301)],
                   [(1153,274,275,291),(1168,262,292,300),(1182,251,316,296),
                    (1202,244,308,294),(1227,243,300,291),(1250,244,294,287),
                    (1277,248,282,280),(1300,252,270,270),(1317,252,257,259),
                    (1335,249,250,249)]),
        ]

    def frame(self, index):
        canvas = self.base.copy()
        for layer in self.hair:
            layer.draw(canvas, tau * index / FRAMES)
        closure = blink(index * STEP_MS / 1000)
        for lid in self.eyes:
            lid.draw(canvas, closure)
        return Image.fromarray(cv2.resize(canvas, OUT, interpolation=cv2.INTER_AREA))


if __name__ == "__main__":
    scene = Manga()
    frames = [scene.frame(i) for i in range(FRAMES)]
    frames[0].save(ASSETS / "paper-plane-breeze.webp", save_all=True,
                   append_images=frames[1:], duration=STEP_MS, loop=0,
                   quality=80, minimize_size=True, kmin=0, kmax=0, method=4)
