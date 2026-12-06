"""Rig the hand-separated transparent ink in the editable OpenRaster master."""
from io import BytesIO
from math import cos, sin
from xml.etree import ElementTree
from zipfile import ZipFile

import cv2
import numpy as np
from PIL import Image


# Each lock has a root, a free end, horizontal travel, lift and a gust delay.
# Measurements are in the original scan so editing or exporting at another
# resolution doesn't change the movement relative to the drawing.
LOCKS = {
    "01 Crown":            ((1320, 12), (1530, 235), 13, 6, .4),
    "02 Back bob":         ((1550, 60), (1730, 480), 38, 17, 1.0),
    "03 Nape tips":        ((1600, 310), (1565, 624), 59, 22, 1.55),
    "04 High flyaways":    ((960, 20), (650, 250), 81, 32, .45),
    "05 Windward ribbons": ((968, 75), (630, 491), 84, 34, .95),
    "06 Hand-side curls":   ((966, 200), (835, 607), 68, 28, 1.5),
    "07 Far temple":       ((1016, 50), (970, 371), 41, 15, 1.2),
    "08 Fringe left":      ((1094, 20), (1077, 310), 43, 15, 1.7),
    "09 Fringe centre":    ((1172, 16), (1144, 277), 44, 14, .66),
    "10 Fringe right":     ((1240, 16), (1325, 251), 38, 15, .2),
    "11 Cheek flyaway":    ((1350, 175), (1280, 457), 42, 18, 1.55),
    "12 Cheek locks":      ((1410, 161), (1320, 564), 56, 24, .67),
    "13 Ear wisps":        ((1445, 215), (1534, 445), 24, 9, 1.8),
}


def smooth(value):
    value = np.clip(value, 0, 1)
    return value * value * (3 - 2 * value)


def load_layers(path):
    with ZipFile(path) as archive:
        stack = ElementTree.fromstring(archive.read("stack.xml"))
        layers = {}
        for layer in stack.iter("layer"):
            image = Image.open(BytesIO(archive.read(layer.attrib["src"]))).convert("LA")
            x, y = int(layer.attrib["x"]), int(layer.attrib["y"])
            layers[layer.attrib["name"]] = (x, y, np.array(image))
    return layers


def paste_sprite(target, layer):
    x, y, tile = layer
    h, w = tile.shape[:2]
    target[y:y+h, x:x+w] = tile


class HairRig:
    def __init__(self, path):
        layers = load_layers(path)
        self.body = layers["Paper and figure"][2][:, :, 0].copy()
        self.clip = layers["Crescent clip"]
        # Leave room on the upwind edge so a fine strand can cross its old silhouette.
        self.box = np.s_[0:706, 472:1774]
        self.v, self.u = np.indices(self.body[self.box].shape, dtype=np.float32)
        x, y = self.u + 472, self.v
        pigment = np.zeros((*self.u.shape, 4), np.uint8)
        distances = []
        sprite = np.zeros((*self.body.shape, 2), np.uint8)
        for i, name in enumerate(LOCKS):
            sprite.fill(0)
            paste_sprite(sprite, layers[name])
            ink, alpha = sprite[self.box].transpose(2, 0, 1)
            distances.append(cv2.distanceTransform((alpha < 10).astype(np.uint8),
                                                   cv2.DIST_L2, 5))
            # Store premultiplied gray plus opacity, separately for locks in front
            # of, and behind, the hand and ear. White paper never enters the warp.
            group = pigment[..., :2] if i < 7 else pigment[..., 2:]
            group[..., 0] += np.rint(ink.astype(np.float32) * alpha / 255).astype(np.uint8)
            group[..., 1] += alpha
        self.pigment = pigment
        nearest = np.argmin(distances, axis=0)
        del distances

        sprite.fill(0)
        paste_sprite(sprite, layers["Holdout - hand and ear"])
        self.holdout = sprite[self.box][..., 1].astype(np.float32) / 255
        self.holdout *= 1 - pigment[..., 1].astype(np.float32) / 255
        sprite.fill(0)
        paste_sprite(sprite, self.clip)
        clip_distance = cv2.distanceTransform((sprite[self.box][..., 1] == 0).astype(np.uint8),
                                              cv2.DIST_L2, 5)
        pin = smooth((y - 12) / 50) * smooth((1762 - x) / 142) * smooth((clip_distance - 2) / 52)
        # Allow the insertions behind the temple and ear to hinge, with the free
        # cheek and ear wisps swinging independently farther down.
        for px, py, radius in [(990, 338, 41), (1550, 315, 41)]:
            pin *= .24 + .76 * smooth(np.hypot(x - px, y - py) / radius)

        # Keep ink registered where a strand crosses an anatomical line on the
        # scan. Its tip is free again past the contact. This prevents a dark
        # edge shared with the finger, eyebrow or ear from being drawn twice.
        contacts = [
            ([(1013,438), (982,457), (952,481), (948,493), (931,510),
              (928,526), (946,582), (955,626), (970,644), (1010,662), (1060,682)], 8, 150),
            ([(967,277), (988,257), (1009,248), (1029,249)], 7, 113),
            ([(1107,207), (1140,187), (1183,175), (1226,169), (1260,172), (1298,177)], 8, 119),
            ([(1460,347), (1495,331), (1528,308), (1548,305), (1569,330),
              (1586,367), (1582,403), (1553,437), (1520,460), (1496,471),
              (1472,475), (1450,495), (1434,522)], 9, 127),
            ([(1534,644), (1535,693)], 5, 130),
        ]
        for points, margin, falloff in contacts:
            guide = np.ones(self.u.shape, np.uint8)
            cv2.polylines(guide, [np.int32(points)-np.int32([472, 0])], False, 0, 1)
            distance = cv2.distanceTransform(guide, cv2.DIST_L2, 5)
            pin *= smooth((distance-margin)/falloff)

        # Blend neighbouring motions at their common roots. Precompute the
        # harmonic coefficients once; every frame then uses just six scalars.
        self.offsets = np.zeros((7, *self.u.shape, 2), np.float32)
        for i, (root, tip, travel, lift, delay) in enumerate(LOCKS.values()):
            dx, dy = tip[0] - root[0], tip[1] - root[1]
            along = np.clip(((x-root[0])*dx + (y-root[1])*dy) / (dx*dx+dy*dy), 0, 1)
            weight = cv2.GaussianBlur((nearest == i).astype(np.float32), (0, 0), 19)
            free = weight * pin * (.035 + .965 * smooth(along))
            lag = delay + .9 * along
            for channel, amplitude, mean, waves in (
                (0, travel, .36, [(.4, lag), (.22, 1.3*lag+.35), (.075, .8*lag+.4)]),
                (1, lift, .26, [(.46, lag+.65), (.24, 1.15*lag+.25), (.09, .8*lag-.4)]),
            ):
                scale = free * amplitude
                self.offsets[0, ..., channel] += scale * mean
                for h, (gain, phase) in enumerate(waves):
                    self.offsets[1+2*h, ..., channel] += scale * gain * np.cos(phase)
                    self.offsets[2+2*h, ..., channel] -= scale * gain * np.sin(phase)
        self.grid = np.dstack((self.u, self.v)) + self.offsets[0]

    def draw(self, canvas, t):
        coords = self.grid.copy()
        for i in range(3):
            angle = (i+1)*t
            coords += self.offsets[1+i*2] * sin(angle) + self.offsets[2+i*2] * cos(angle)
        warped = cv2.remap(self.pigment, coords, None, cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_CONSTANT)
        self.composite(canvas, warped)

    def composite(self, canvas, warped):
        back, back_alpha, front, front_alpha = warped.transpose(2, 0, 1)
        visible = 1 - self.holdout
        # The two packs are mutually exclusive at rest. After interpolation their
        # coverage is additive at the shared seam, just like subpixel ink coverage.
        alpha = back_alpha * visible + front_alpha
        gray = back * visible + front
        paper = canvas[self.box]
        paper[:] = np.rint(np.clip(gray + paper * (1 - alpha/255), 0, 255)).astype(np.uint8)
        x, y, tile = self.clip
        h, w = tile.shape[:2]
        patch = canvas[y:y+h, x:x+w]
        amount = tile[..., 1].astype(np.float32) / 255
        patch[:] = np.rint(patch * (1 - amount) + tile[..., 0] * amount).astype(np.uint8)
