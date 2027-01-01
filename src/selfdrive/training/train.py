"""Train the steering-angle model from a recorded driving dataset."""

import argparse
from pathlib import Path

import cv2
import numpy as np

from ..perception.preprocess import preprocess
from .augment import random_augment
from .data import balance, load_log


def batches(paths, angles, batch_size, augment, seed):
    """Yield random ``(images, angles)`` batches forever."""
    rng = np.random.default_rng(seed)
    while True:
        indices = rng.integers(0, len(paths), batch_size)
        images = []
        for index in indices:
            image = cv2.imread(paths[index])
            if image is None:
                raise FileNotFoundError(paths[index])
            if augment:
                image = random_augment(image, rng)
            images.append(preprocess(image))
        yield np.stack(images), angles[indices].astype(np.float32)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default="data/self_driving")
    parser.add_argument("--output", default="models/steering_model.h5")
    parser.add_argument("--epochs", type=int, default=500)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--seed", type=int, default=6)
    args = parser.parse_args(argv)

    import keras
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.model_selection import train_test_split

    from .model import build_model

    data = balance(load_log(args.data_dir), seed=args.seed)
    x_train, x_valid, y_train, y_valid = train_test_split(
        data["image"].to_numpy(),
        data["steering"].to_numpy(),
        test_size=0.25,
        random_state=args.seed,
    )
    print(f"Training samples: {len(x_train)}  Validation samples: {len(x_valid)}")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    model = build_model()
    model.summary()
    history = model.fit(
        batches(x_train, y_train, args.batch_size, augment=True, seed=args.seed),
        steps_per_epoch=max(1, len(x_train) // args.batch_size),
        validation_data=batches(x_valid, y_valid, 32, augment=False, seed=args.seed + 1),
        validation_steps=max(1, len(x_valid) // 32),
        epochs=args.epochs,
        callbacks=[keras.callbacks.ModelCheckpoint(str(output), save_best_only=True)],
    )

    plt.plot(history.history["loss"], label="training")
    plt.plot(history.history["val_loss"], label="validation")
    plt.xlabel("Epoch")
    plt.ylabel("MSE")
    plt.legend()
    plt.savefig(output.with_suffix(".loss.png"), dpi=150)
    print(f"Best model saved to {output}")


if __name__ == "__main__":
    main()
