from types import SimpleNamespace

import numpy as np
import pytest

from selfdrive.control.gestures import GestureTracker
from selfdrive.control.voice import match_command
from selfdrive.perception.distance import calibrate_focal_length, distance_cm
from selfdrive.perception.preprocess import preprocess
from selfdrive.protocol import Command
from selfdrive.training.augment import random_augment
from selfdrive.training.data import balance, load_log


def hand(**y_by_index):
    points = [SimpleNamespace(x=0.1 * (i % 5), y=0.5, z=0.0) for i in range(21)]
    for key, value in y_by_index.items():
        points[int(key[1:])].y = value
    return points


def test_gesture_is_edge_triggered():
    fist = hand(p4=0.9, p8=0.9, p12=0.9, p16=0.9, p20=0.9)
    tracker = GestureTracker()
    assert tracker.update("Left", fist) == [("Fist", Command.LIGHT_ON)]
    assert tracker.update("Left", fist) == []
    tracker.update("Left", hand())
    assert tracker.update("Left", fist) == [("Fist", Command.LIGHT_ON)]


@pytest.mark.parametrize(
    "text, command",
    [
        ("تحرك لأقدام", Command.FORWARD),
        ("روح شمال", Command.LEFT),
        ("روح للنص", Command.CENTER),
        ("stop", Command.STOP),
        ("تحرك للخلف", None),
        ("", None),
    ],
)
def test_voice_keywords(text, command):
    assert match_command(text) == command


def test_distance_round_trip():
    focal = calibrate_focal_length(pixel_width=64, known_distance_cm=50)
    assert distance_cm(64, focal_px=focal) == pytest.approx(50)


def test_preprocess_shape_and_size_check():
    out = preprocess(np.zeros((480, 640, 3), np.uint8))
    assert out.shape == (66, 200, 3) and out.dtype == np.float32
    with pytest.raises(ValueError):
        preprocess(np.zeros((240, 320, 3), np.uint8))


def test_augment_keeps_shape():
    image = np.full((480, 640, 3), 100, np.uint8)
    rng = np.random.default_rng(0)
    for _ in range(20):
        out = random_augment(image, rng)
        assert out.shape == image.shape and out.dtype == np.uint8


def test_load_and_balance(tmp_path):
    rows = [f"C:\\rec\\IMG\\{i}.jpg,{62 if i < 50 else 10 + i}" for i in range(60)]
    (tmp_path / "driving_log.csv").write_text("\n".join(rows))
    data = load_log(tmp_path)
    assert data["image"][0] == str(tmp_path / "IMG" / "0.jpg")
    assert len(balance(data, max_per_bin=5)) < len(data)
