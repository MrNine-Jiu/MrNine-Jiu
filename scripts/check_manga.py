"""Regression check for the hair/skin boundary on uncompressed, full-size frames."""
import cv2
import numpy as np

from render_manga import FRAMES, STEP_MS, Manga, blink


def check():
    scene = Manga()
    regions = {
        "visible neck and collar": [(1509,647), (1551,647), (1573,678), (1623,665),
                                    (1670,647), (1741,687), (1759,788), (1476,802)],
        "hand": [(969,508), (984,483), (1003,473), (1020,501), (1041,518),
                 (1106,551), (1181,604), (1144,677), (1062,674), (981,642), (961,605)],
        "mouth and chin": [(1045,424), (1100,407), (1197,419), (1199,516),
                           (1171,553), (1115,535), (1040,505)],
        "ear interior": [(1538,339), (1552,344), (1568,365), (1569,394), (1548,419),
                         (1537,419), (1537,406), (1537,376), (1527,360)],
    }
    fixed = np.zeros(scene.base.shape, np.uint8)
    for polygon in regions.values():
        cv2.fillPoly(fixed, [np.int32(polygon)], 1)
    fixed = fixed.astype(bool)
    patches = {
        "left fan": np.s_[370:520,610:807], "forehead bangs": np.s_[215:302,1020:1168],
        "cheek strands": np.s_[410:555,1291:1400], "nape": np.s_[555:620,1585:1700],
    }
    first = scene.full_frame(0)
    changes = dict.fromkeys(patches, 0)
    for i in range(FRAMES):
        frame = scene.full_frame(i)
        if not np.array_equal(frame[fixed], scene.base[fixed]):
            raise AssertionError(f"A stationary anatomical contour moved in frame {i}")

        eye_reference = scene.base.copy()
        for lid in scene.eyes:
            lid.draw(eye_reference, blink(i * STEP_MS / 1000))
        for eye in (np.s_[331:360,1010:1045], np.s_[248:296,1190:1243]):
            if not np.array_equal(frame[eye], eye_reference[eye]):
                raise AssertionError(f"Hair altered the blink in frame {i}")

        for name, box in patches.items():
            changed = np.mean(cv2.absdiff(frame[box], first[box]) > 12)
            changes[name] = max(changes[name], changed)
    if min(changes.values()) < .04:
        raise AssertionError(f"Missing local hair movement: {changes}")
    if not np.array_equal(first, scene.full_frame(FRAMES)):
        raise AssertionError("The wind does not return to its starting pose")
    print(f"Checked {FRAMES} frames; stationary skin, blinks, moving strands and loop verified.")


if __name__ == "__main__":
    check()
