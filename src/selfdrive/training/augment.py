"""Random pan, zoom and brightness augmentation (OpenCV).

Horizontal flipping is deliberately absent: the labels are servo angles, so
mirroring would need ``2 * centre - angle`` and a measured centre position.
"""

import cv2
import numpy as np


def _affine(image, matrix):
    height, width = image.shape[:2]
    return cv2.warpAffine(image, matrix, (width, height))


def pan(image, rng, limit=0.1):
    height, width = image.shape[:2]
    tx, ty = rng.uniform(-limit, limit, 2) * (width, height)
    return _affine(image, np.float32([[1, 0, tx], [0, 1, ty]]))


def zoom(image, rng, low=1.0, high=1.3):
    height, width = image.shape[:2]
    matrix = cv2.getRotationMatrix2D((width / 2, height / 2), 0, rng.uniform(low, high))
    return _affine(image, matrix)


def brightness(image, rng, low=0.2, high=1.2):
    return np.clip(image * rng.uniform(low, high), 0, 255).astype(np.uint8)


def random_augment(image, rng):
    for transform in (pan, zoom, brightness):
        if rng.random() < 0.5:
            image = transform(image, rng)
    return image
