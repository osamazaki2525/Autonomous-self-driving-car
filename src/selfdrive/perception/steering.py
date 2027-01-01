"""Steering angle prediction with the trained Keras model."""

import numpy as np

from .preprocess import preprocess


class SteeringPredictor:
    def __init__(self, model_path):
        from keras.models import load_model

        self.model = load_model(model_path, compile=False)

    def predict(self, image_bgr) -> float:
        batch = preprocess(image_bgr)[np.newaxis]
        return float(np.asarray(self.model(batch, training=False)).reshape(-1)[0])
