"""Render the café push-in and its return with the original painted wordmark."""
import argparse
from fractions import Fraction
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

# Older Pillow releases need the external AVIF plugin to register its encoder.
Image.init()
if "AVIF" not in Image.SAVE_ALL:
    import pillow_avif

from render_cafe import ASSETS, ease, letter_mask


def read_shot(path):
    cap = cv2.VideoCapture(str(path))
    frames = []
    try:
        rate = Fraction(cap.get(cv2.CAP_PROP_FPS)).limit_denominator(10000)
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    finally:
        cap.release()
    if len(frames) < 2 or rate <= 0:
        raise ValueError("Expected a café push-in with at least two frames and a valid frame rate.")
    height, width = frames[0].shape[:2]
    if width != 3 * height:
        raise ValueError("The original café banner has a 3:1 aspect ratio.")
    return frames, rate


def wall_transforms(frames):
    # Estimate each pose relative to the first frame to avoid cumulative drift.
    def tracking_image(frame):
        # Landmarks are in 960-wide reference coordinates; render at source resolution.
        return cv2.resize(cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY), (960, 320),
                          interpolation=cv2.INTER_AREA)

    first = tracking_image(frames[0])
    facade = np.zeros_like(first)
    facade[40:300, :520] = 255
    pts = cv2.goodFeaturesToTrack(first, 700, .005, 6, mask=facade)
    transforms = [np.eye(2, 3)]
    for i, frame in enumerate(frames[1:], 1):
        current = tracking_image(frame)
        found, status, _ = cv2.calcOpticalFlowPyrLK(first, current, pts, None,
                                                   winSize=(31, 31), maxLevel=4)
        good = status.ravel().astype(bool)
        pose, inliers = cv2.estimateAffinePartial2D(pts[good], found[good],
                                                   ransacReprojThreshold=2)
        if pose is None or inliers.sum() < 18:
            raise ValueError(f"Lost the wall at frame {i}")
        transforms.append(pose)
    poses = np.asarray(transforms)
    # Smooth tracking noise while preserving camera travel at both ends.
    pad = np.pad(poses, ((2, 2), (0, 0), (0, 0)), mode="edge")
    poses[1:-1] = sum(k * pad[i+1:i+len(poses)-1] for i, k in
                      enumerate((1/16, 4/16, 6/16, 4/16, 1/16)))
    return poses


def cafe_ornaments():
    """Draw the cup and brass rule in the same wall coordinates as the lettering."""
    scale = 4
    mask = np.zeros((174 * scale, 208 * scale), dtype=np.uint8)

    def stroke(points, weight=1.4):
        pixels = np.rint(np.asarray(points) * scale).astype(np.int32)
        cv2.polylines(mask, [pixels], False, 255, round(weight * scale), cv2.LINE_AA)

    def curve(start, control1, control2, end, weight=1.4):
        t = np.linspace(0, 1, 40)[:, None]
        points = ((1-t)**3 * np.array(start) + 3*(1-t)**2*t * np.array(control1)
                  + 3*(1-t)*t**2 * np.array(control2) + t**3 * np.array(end))
        stroke(points, weight)

    # A demitasse with an elliptical rim, a swept handle and two curls of steam.
    curve((90, 30), (90, 42), (95, 46), (103, 46), 1.9)
    curve((103, 46), (111, 46), (116, 40), (116, 30), 1.9)
    curve((90, 30), (92, 26.8), (114, 26.8), (116, 30))
    curve((90, 30), (94, 33.5), (112, 33.5), (116, 30))
    curve((116, 32), (128, 27), (125, 40), (114, 40), 1.6)
    curve((85, 46), (93, 51), (112, 51), (120, 46), 1.7)
    curve((99, 25), (103, 21), (94, 19), (101, 13))
    curve((107, 24), (111, 20), (105, 19), (110, 15), 1.1)
    for left, right in [(49, 78), (131, 160)]:
        stroke([(left, 38), (right, 38)], 1)

    # The little diamond is open so the painted wall shows through the brass.
    stroke([(17, 164), (95, 164)], 1.25)
    stroke([(113, 164), (191, 164)], 1.25)
    stroke([(98, 164), (104, 161), (110, 164), (104, 167), (98, 164)], 1.3)
    return mask


class Wordmark:
    def __init__(self):
        original = np.asarray(Image.open(ASSETS / "cafe-still.webp").convert("RGB"))
        mask = letter_mask(original)
        x, y, w, h = cv2.boundingRect(mask)
        # The artwork sits on the left wall; reserve left padding at maximum zoom.
        self.placement = np.array([[334/w, 0, 76], [0, 334/w, 120], [0, 0, 1]])
        self.ink = original[y:y+h, x:x+w].astype(np.float32)
        self.alpha = mask[y:y+h, x:x+w].astype(np.float32) / 255
        inside = cv2.distanceTransform(mask, cv2.DIST_L2, 5)[y:y+h, x:x+w]
        self.outline = 1 - ease((inside - 2.8)/2.2)
        self.column = np.linspace(0, 1, w, dtype=np.float32)
        self.ornaments = cafe_ornaments()
        self.ornament_placement = np.array([[.25, 0, 139], [0, .25, 64], [0, 0, 1]])

    def paint(self, frame, camera, progress, returning):
        if returning:
            # The same wall travels back, while all of the lettering fades together.
            opacity = ease(progress)
        else:
            stroke = ease((progress*2.8-self.column)/.15)
            fill = ease(((progress-.15)*2.2-self.column)/.23)
            opacity = np.maximum(.92*stroke*self.outline, fill)
        alpha = self.alpha * opacity
        # Warp premultiplied ink to avoid a dark halo at the antialiased edges.
        ink = np.dstack((self.ink*alpha[..., None], alpha))
        to_screen = (frame.shape[1] / 960) * (camera @ self.placement)
        warped = cv2.warpAffine(ink, to_screen, frame.shape[1::-1],
                                flags=cv2.INTER_LINEAR)
        coverage = warped[..., 3:]
        rgb = warped[..., :3] + frame * (1-coverage)
        sign_pose = (frame.shape[1] / 960) * (camera @ self.ornament_placement)
        brass = cv2.warpAffine(self.ornaments, sign_pose, frame.shape[1::-1])
        tint = np.array([239, 207, 151], dtype=np.float32)
        strength = (.82 / 255) * (ease(progress) if returning else ease(progress / .58))
        rgb += (tint - rgb) * (brass.astype(np.float32) * strength)[..., None]
        return Image.fromarray(np.uint8(np.clip(rgb+.5, 0, 255)))


def render(source):
    frames, rate = read_shot(source)
    cameras = wall_transforms(frames)
    mark = Wordmark()
    last = len(frames)-1
    # Each endpoint plays exactly once, even across the loop boundary.
    order = [*range(last+1), *range(last-1, 0, -1)]
    animation = [mark.paint(frames[i], cameras[i], i/last, tick>last)
                 for tick, i in enumerate(order)]
    playback_rate = rate * Fraction(4, 5)
    ticks = [round(1000*i/playback_rate) for i in range(len(order)+1)]
    durations = [b-a for a, b in zip(ticks, ticks[1:])]
    del frames
    animation[last].save(ASSETS / "cafe-window-sign-still.webp", quality=92, method=6)
    animation[0].save(ASSETS / "cafe-window-sign.avif", format="AVIF", save_all=True,
                      append_images=animation[1:], duration=durations, loop=0,
                      quality=65, speed=6, max_threads=3, subsampling="4:2:0")
    # Use the same cut for browsers requiring WebP. The smaller fallback limits
    # the download on those devices while preserving high-density desktop detail.
    if animation[0].width > 1440:
        for i, frame in enumerate(animation):
            animation[i] = frame.resize((1440, 480), Image.Resampling.LANCZOS)
    animation[0].save(ASSETS / "cafe-window-sign.webp", save_all=True,
                      append_images=animation[1:], duration=durations, loop=0,
                      quality=77, method=4, kmin=4, kmax=6)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original forward shot (MP4)")
    render(parser.parse_args().source)
