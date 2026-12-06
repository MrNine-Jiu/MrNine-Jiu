"""Render the café push-in and its return with the original painted wordmark."""
import argparse
from fractions import Fraction
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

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
    if len(frames) < 2 or rate <= 0 or frames[0].shape[:2] != (320, 960):
        raise ValueError("Expected the 960 × 320 café push-in with a valid frame rate.")
    return frames, rate


def wall_transforms(frames):
    # Estimate each pose relative to the first frame to avoid cumulative drift.
    first = cv2.cvtColor(frames[0], cv2.COLOR_RGB2GRAY)
    facade = np.zeros_like(first)
    facade[40:300, :520] = 255
    pts = cv2.goodFeaturesToTrack(first, 700, .005, 6, mask=facade)
    transforms = [np.eye(2, 3)]
    for i, frame in enumerate(frames[1:], 1):
        current = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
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
        warped = cv2.warpAffine(ink, camera @ self.placement, frame.shape[1::-1],
                                flags=cv2.INTER_LINEAR)
        coverage = warped[..., 3:]
        rgb = warped[..., :3] + frame * (1-coverage)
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
    ticks = [round(1000*i/rate) for i in range(len(order)+1)]
    durations = [b-a for a, b in zip(ticks, ticks[1:])]
    animation[last].save(ASSETS / "cafe-camera-still.webp", quality=92, method=6)
    animation[0].save(ASSETS / "cafe-camera.webp", save_all=True,
                      append_images=animation[1:], duration=durations, loop=0,
                      quality=77, method=4, kmin=4, kmax=6)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original forward shot (MP4)")
    render(parser.parse_args().source)
