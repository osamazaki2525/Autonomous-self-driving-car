# Lane centering

The car keeps to its lane using one forward-facing camera. A convolutional neural network looks
at each frame and outputs a steering angle. There is no explicit lane-line detection: the model
learns the mapping from image to steering from human driving (behavioural cloning).

![Lane centering demo](media/lane-centering.gif)

```mermaid
flowchart LR
    A[Camera frame<br/>640x480] --> B[Crop road<br/>rows 250-450]
    B --> C[YUV, blur,<br/>resize 200x66]
    C --> D[CNN]
    D --> E[Steering angle]
    E -- TCP --> F[ESP32-CAM]
```

## 1. Data collection

The car was driven manually on a closed track for about 25 minutes. Camera frames were recorded
together with the steering angle at that moment, so every image is its own labelled example.
Labels are servo angles in degrees.

![Training data](https://osamanader55.pythonanywhere.com/static/images/data.jpg)

The saved training run split the samples into 9,087 for training and 3,030 for validation
(75 / 25).

## 2. Balancing

Driving data tends to contain far more of some angles than others, which pushes a model toward
predicting the common ones. The angles are grouped into 5 histogram bins and each bin is capped
at 6,000 samples.

## 3. Augmentation

Each transform is applied to a training image with 50% probability. Validation images are
never augmented.

| Transform | Range | Purpose |
|---|---|---|
| Pan | up to 10% horizontally and vertically | Camera position changes |
| Zoom | 1.0x to 1.3x | Distance changes |
| Brightness | 0.2x to 1.2x | Lighting changes |

![Augmentation example](https://osamanader55.pythonanywhere.com/static/images/augImage.jpg)

## 4. Preprocessing

The same function (`perception/preprocess.py`) is used for training and driving.

1. Keep rows 250 to 450, removing most of the background.
2. Convert to YUV, as in NVIDIA's end-to-end driving work.
3. Apply a 3x3 Gaussian blur to reduce noise.
4. Resize to 200x66, the network input size.
5. Scale pixel values to 0-1.

![Preprocessing](https://osamanader55.pythonanywhere.com/static/images/imageProcess.jpg)

## 5. Model

A modified version of NVIDIA's PilotNet architecture, with batch normalisation and dropout
added to reduce overfitting (253,763 parameters).

| Layer | Details | Output shape |
|---|---|---|
| Input | YUV image | 66 x 200 x 3 |
| Conv 1 | 24 filters, 5x5, stride 2 | 31 x 98 x 24 |
| Conv 2 | 36 filters, 5x5, stride 2 | 14 x 47 x 36 |
| Conv 3 | 48 filters, 5x5, stride 2 | 5 x 22 x 48 |
| Conv 4 | 64 filters, 3x3, dropout 0.3 | 3 x 20 x 64 |
| Conv 5 | 64 filters, 3x3, dropout 0.3 | 1 x 18 x 64 |
| Flatten | | 1152 |
| Dense 1 | 100 units, dropout 0.5 | 100 |
| Dense 2 | 50 units, dropout 0.3 | 50 |
| Dense 3 | 10 units | 10 |
| Output | 1 unit, linear | steering angle |

All hidden layers use ELU. Batch normalisation follows each convolution and the first two
dense layers.

## 6. Training

| Setting | Value |
|---|---|
| Loss | Mean squared error (regression) |
| Optimizer | Adam, learning rate 0.0001 |
| Batch size | 64 |
| Schedule | 500 epochs on raw data, then 1000 on augmented data |

![Training and validation loss](https://osamanader55.pythonanywhere.com/static/images/loss.jpg)

`selfdrive-train` runs a single augmented phase (500 epochs by default) and keeps the model
with the lowest validation loss. It does not reproduce the two-phase schedule automatically.

## 7. Driving

1. The ESP32-CAM streams JPEG frames to the laptop over Wi-Fi.
2. Each frame is preprocessed and passed through the network.
3. The predicted angle is sent back to the ESP32-CAM as text, for example `51.1`.

The code that turns this angle into servo movement on the car is not in this repository
(see [protocol.md](protocol.md)).

## Limitations and next steps

- The model controls steering only; speed is not predicted.
- It was trained on one track, so other surfaces or lighting would likely need new data.
- The crop assumes the same camera height and tilt used during recording.
- Next steps: predict throttle, and report steering error on a separate test drive.
