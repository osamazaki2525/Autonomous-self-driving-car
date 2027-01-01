"""Hand gesture rules over the 21 MediaPipe hand landmarks."""

import math

from ..protocol import Command

FINGERS = [(8, 6), (12, 10), (16, 14), (20, 18)]  # (tip, pip): index..pinky


def is_fist(lm) -> bool:
    pairs = [(4, 2), (8, 5), (12, 9), (16, 13), (20, 17)]  # (tip, base)
    return sum(lm[tip].y > lm[base].y for tip, base in pairs) >= 4


def is_ok_sign(lm) -> bool:
    touching = math.dist((lm[4].x, lm[4].y, lm[4].z), (lm[8].x, lm[8].y, lm[8].z)) < 0.05
    return touching and all(lm[tip].y < lm[pip].y for tip, pip in FINGERS[1:])


def is_rock_on(lm) -> bool:
    return lm[8].y < lm[6].y and lm[20].y < lm[18].y and lm[12].y > lm[10].y and lm[16].y > lm[14].y


# The three rules below are experiments that are not mapped to any command.
def is_live_long(lm) -> bool:
    return (
        abs(lm[8].x - lm[12].x) < 0.05
        and abs(lm[16].x - lm[20].x) < 0.05
        and abs(lm[12].x - lm[16].x) > 0.07
    )


def is_pointing(lm, hand) -> bool:
    sign = 1 if hand == "Left" else -1
    index_out = sign * (lm[8].x - lm[6].x) > 0
    others_folded = all(sign * (lm[tip].x - lm[pip].x) < 0 for tip, pip in FINGERS[1:])
    return index_out and others_folded and lm[4].y < lm[3].y


def is_thumbs_up(lm) -> bool:
    folded = all(lm[tip].y >= lm[pip].y for tip, pip in FINGERS)
    return folded and lm[4].y < lm[3].y < lm[2].y


RULES = {"OK": is_ok_sign, "Rock": is_rock_on, "Fist": is_fist}

COMMANDS = {
    ("Left", "OK"): Command.FORWARD,
    ("Left", "Rock"): Command.RIGHT,
    ("Left", "Fist"): Command.LIGHT_ON,
    ("Right", "OK"): Command.STOP,
    ("Right", "Rock"): Command.LEFT,
    ("Right", "Fist"): Command.LIGHT_OFF,
}


class GestureTracker:
    """Reports a command only when a gesture first appears (edge triggered)."""

    def __init__(self):
        self._active = set()

    def update(self, hand, landmarks) -> list:
        """Return ``(gesture, command)`` pairs that started on this frame."""
        started = []
        for name, rule in RULES.items():
            key = (hand, name)
            if not rule(landmarks):
                self._active.discard(key)
            elif key not in self._active:
                self._active.add(key)
                started.append((name, COMMANDS[key]))
        return started
