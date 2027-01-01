"""NVIDIA PilotNet-style CNN with batch normalisation and dropout."""

import keras
from keras import layers


def build_model(learning_rate=1e-4) -> keras.Model:
    model = keras.Sequential([keras.Input(shape=(66, 200, 3))])
    for filters in (24, 36, 48):
        model.add(layers.Conv2D(filters, 5, strides=2, activation="elu"))
        model.add(layers.BatchNormalization())
    for _ in range(2):
        model.add(layers.Conv2D(64, 3, activation="elu"))
        model.add(layers.BatchNormalization())
        model.add(layers.Dropout(0.3))
    model.add(layers.Flatten())
    for units, dropout in ((100, 0.5), (50, 0.3)):
        model.add(layers.Dense(units, activation="elu"))
        model.add(layers.BatchNormalization())
        model.add(layers.Dropout(dropout))
    model.add(layers.Dense(10, activation="elu"))
    model.add(layers.Dense(1))
    model.compile(optimizer=keras.optimizers.Adam(learning_rate), loss="mse")
    return model
