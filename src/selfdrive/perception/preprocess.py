"""Image preprocessing shared by steering training and inference."""

import cv2
import numpy as np

ROI_ROWS = (250, 450)
INPUT_SIZE = (200, 66)  # width, height


def preprocess(image_bgr: np.ndarray) -> np.ndarray:
    """Crop the road region and convert a BGR frame to the network input."""
    top, bottom = ROI_ROWS
    if image_bgr.shape[0] < bottom:
        raise ValueError(
            f"frame height {image_bgr.shape[0]} is smaller than {bottom}; "
            "set the camera to VGA (640x480) or larger"
        )
    roi = image_bgr[top:bottom, :, :]
    yuv = cv2.cvtColor(roi, cv2.COLOR_BGR2YUV)
    yuv = cv2.GaussianBlur(yuv, (3, 3), 0)
    yuv = cv2.resize(yuv, INPUT_SIZE)
    return (yuv / 255.0).astype(np.float32)
