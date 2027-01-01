"""Thin wrapper around Ultralytics YOLO."""

from dataclasses import dataclass

import cv2


@dataclass
class Detection:
    name: str
    confidence: float
    box: tuple  # x1, y1, x2, y2

    @property
    def center(self):
        x1, y1, x2, y2 = self.box
        return (x1 + x2) // 2, (y1 + y2) // 2

    @property
    def width(self):
        return self.box[2] - self.box[0]


class Detector:
    def __init__(self, weights, confidence=0.5):
        from ultralytics import YOLO

        self.model = YOLO(weights)  # Ultralytics picks the GPU when available
        self.confidence = confidence

    def detect(self, image) -> list:
        result = self.model.predict(image, conf=self.confidence, verbose=False)[0]
        return [
            Detection(result.names[int(cls)], float(conf), tuple(int(v) for v in box))
            for box, cls, conf in zip(
                result.boxes.xyxy.tolist(), result.boxes.cls.tolist(), result.boxes.conf.tolist()
            )
        ]


def draw(image, detection, extra_lines=()):
    """Draw a labelled box on ``image`` in place."""
    x1, y1, x2, y2 = detection.box
    cv2.rectangle(image, (x1, y1), (x2, y2), (8, 255, 0), 2)
    lines = [f"{detection.name} {int(detection.confidence * 100)}%", *extra_lines]
    for index, text in enumerate(lines):
        cv2.putText(
            image, text, (x1, y1 + 25 * index), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2
        )
