"""Monocular depth with Depth Anything V2.

The model returns *relative inverse* depth: larger values are closer. The values
are not in metres.
"""

import sys

import numpy as np

MODEL_CONFIGS = {
    "vits": {"encoder": "vits", "features": 64, "out_channels": [48, 96, 192, 384]},
    "vitb": {"encoder": "vitb", "features": 128, "out_channels": [96, 192, 384, 768]},
    "vitl": {"encoder": "vitl", "features": 256, "out_channels": [256, 512, 1024, 1024]},
}


class DepthEstimator:
    def __init__(self, checkpoint, encoder="vits", repo_path=None):
        if repo_path:
            sys.path.append(str(repo_path))
        import torch
        from depth_anything_v2.dpt import DepthAnythingV2

        if torch.cuda.is_available():
            device = "cuda"
        elif torch.backends.mps.is_available():
            device = "mps"
        else:
            device = "cpu"
        model = DepthAnythingV2(**MODEL_CONFIGS[encoder])
        model.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=True))
        self.model = model.to(device).eval()

    def infer(self, image_bgr) -> np.ndarray:
        return self.model.infer_image(image_bgr)  # HxW float map


def colorize(depth: np.ndarray) -> np.ndarray:
    """Convert a depth map to a BGR image for display."""
    import matplotlib

    span = float(depth.max() - depth.min()) or 1.0
    scaled = ((depth - depth.min()) / span * 255).astype(np.uint8)
    rgb = matplotlib.colormaps["Spectral_r"](scaled)[:, :, :3] * 255
    return np.ascontiguousarray(rgb[:, :, ::-1].astype(np.uint8))
