# Autonomous Self-Driving Car Prototype

![STM32](https://img.shields.io/badge/STM32-F103C8T6-03234B?logo=stmicroelectronics)
![Python](https://img.shields.io/badge/Python-3.10-3776AB?logo=python&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Keras-FF6F00?logo=tensorflow&logoColor=white)
![YOLO](https://img.shields.io/badge/YOLO-v12-111F68)

A 1:10-scale car that **steers itself using one camera**. An ESP32-CAM streams video over Wi-Fi,
a GPU laptop runs the AI models, and an STM32 controls the vehicle.

**[Watch the demos](https://youtube.com/playlist?list=PL14S8sM-sb2B32NemRaKtUggi25vcXIUT)** · **[Project page](https://osamanader55.pythonanywhere.com/self-driving-Car/)**

## Lane centering

A CNN watches the road and predicts the steering angle directly, learned from my manual driving.
No lane-line detection and no LiDAR.

![Lane centering: camera view with predicted angle, and the car on the track](docs/lane-centering.gif)

*Left: the car's camera with the predicted steering angle. Right: the car on the track.*
[Watch the full video](https://www.youtube.com/watch?v=XoIUX9xYDOE).

```mermaid
flowchart LR
    A[Camera frame] --> B[preprocessing] --> C[CNN] --> D[Steering angle] --> E[send control]
```

| Data | Model | Training |
|---|---|---|
| About 25 min of manual driving | Modified NVIDIA PilotNet, 253,763 parameters | 500 epochs on raw data, then 1000 augmented |

**[How it was built and trained →](docs/lane-centering.md)**

## Features at a glance

| Feature | What it does | Demo |
|---|---|---|
| **Lane centering** | Predicts the steering angle from the camera | [Video](https://www.youtube.com/watch?v=XoIUX9xYDOE) |
| **Traffic lights and signs** | Detects objects on thr road | |
| **Depth-based stopping** | Stops for nearby cars, red lights and stop signs | [Video](https://www.youtube.com/watch?v=JUzRpT87SU0) |
| **Gesture and voice control** | Hand signs, Arabic and English commands | [Video](https://www.youtube.com/watch?v=NK6LTzw5TGE) |
| **Driver assistance** | Obstacle avoidance and blind spot warning with ultrasonic sensors | |
| **Auto parking** | Timed state machine on the STM32 | |

The control loop runs at about 12 FPS with GPU acceleration. The recall and frame rate were
measured during the project; the evaluation scripts are not in this repository.
[How each feature works →](docs/features.md)

![The prototype car](https://osamanader55.pythonanywhere.com/static/images/car.jpg)

## Architecture

```mermaid
flowchart LR
    CAM[ESP32-CAM] -- "JPEG frames, TCP 12346" --> PC[Laptop with GPU<br/>selfdrive package]
    PC -- "commands / angle, TCP 12345" --> CAM
    CAM -. "bridge firmware<br/>(not in this repo)" .-> MCU[STM32F103C8T6]
    MCU --> ACT[DC motor + servo]
    US[6x HC-SR04] --> MCU
    MCU --> WARN[LEDs + buzzer]
```

> **Status:** this is a research/learning prototype. The ESP32-CAM sketch is not included, and
> the laptop and STM32 use different command letters, so the sketch has to translate between
> them. See [docs/protocol.md](docs/protocol.md) and [docs/known-issues.md](docs/known-issues.md).

## Hardware

STM32F103C8T6 (Blue Pill), ESP32-CAM, L298N motor driver, MG996R steering servo, DC gear motor,
6 × HC-SR04, buck converter, 3-cell LiPo battery and a
[3D-printed 1:10 chassis](https://www.printables.com/model/447947-chassis-110-adaptable-dks-basic).
Wiring is in [docs/hardware.md](docs/hardware.md).

## Results

| Test track | Detection and depth |
|---|---|
| ![Test track](https://osamanader55.pythonanywhere.com/static/images/track2.jpg) | ![Depth estimation](https://osamanader55.pythonanywhere.com/static/images/depth.jpg) |

[More videos: additional demo](https://www.youtube.com/watch?v=kOgZX4lRixM)

## Repository layout

```
├── firmware/
│   ├── stm32/              STM32F103 firmware (STM32 HAL)
│   │   ├── App/            Application logic: modes, assistance features, parking
│   │   ├── ECUAL/          Drivers: motor, servo, ultrasonic, LED, buzzer
│   │   ├── Core/           CubeMX-generated startup and peripheral setup
│   │   ├── Drivers/        ST HAL and CMSIS (third party)
│   │   └── Makefile
│   └── esp32cam/           Interface the camera firmware must implement
├── src/selfdrive/          Laptop software
│   ├── apps/               One runnable program per driving mode
│   ├── net/                Frame server and command client
│   ├── perception/         Preprocessing, steering, detection, depth, distance
│   ├── control/            Gesture rules and voice keywords
│   ├── training/           Dataset, augmentation, model, training script
│   └── tools/              Link and model debugging utilities
├── tests/
├── docs/                   Hardware wiring, protocol, known issues, change log
├── models/                 Put model weights here (not tracked)
└── data/                   Put training data here (not tracked)
```

## Getting started

### 1. STM32 firmware

Needs `arm-none-eabi-gcc` with newlib, `make`, and `st-flash` for flashing.

```bash
cd firmware/stm32
make
make flash
```

Wiring is described in [docs/hardware.md](docs/hardware.md). **Read the voltage warning there
before connecting the sensors.**

### 2. Laptop software

Python 3.10 is recommended. Install only the extras you need:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[lane]"           # also: vision, gesture, voice, train, dev
```

For GPU inference, install the CUDA build of PyTorch / TensorFlow that matches your system.
Weights and voice models are listed in [models/README.md](models/README.md).

### 3. Run a mode

Laptop and ESP32-CAM must be on the same network.

```bash
export ESP32_IP=192.168.1.50       # PowerShell: $env:ESP32_IP="192.168.1.50"
```

| Mode | Command | Extra |
|---|---|---|
| Lane centering | `selfdrive-lane` | `lane` |
| Depth-based stopping | `selfdrive-depth-stop --depth-repo ../Depth-Anything-V2` | `vision` |
| Sign distance (display only) | `selfdrive-sign-distance` | `vision` |
| Gesture control | `selfdrive-gesture --source 0` | `gesture` |
| Voice control | `selfdrive-voice --lang ar` | `voice` |
| Keyboard test console | `selfdrive-teleop` | none |

Every program supports `--help`. Run one driving mode at a time.

Debugging tools: `python -m selfdrive.tools.echo_server` checks the network link, and
`python -m selfdrive.tools.detect_image photo.jpg` checks a YOLO model.

### Gesture and voice commands

| Action | Gesture | Voice (examples) |
|---|---|---|
| Forward | Left hand OK | `forward`, أمام |
| Stop | Right hand OK | `stop`, قف |
| Turn right | Left hand "rock" | `right`, يمين |
| Turn left | Right hand "rock" | `left`, يسار |
| Center steering | | `str`, منتصف |
| Light on / off | Left / right fist | `open` / `close`, فتح / قفل |

## Training the steering model

Place the recording in `data/self_driving/` (`driving_log.csv` with `image,steering` rows, and
an `IMG/` folder), then:

```bash
pip install -e ".[train]"
selfdrive-train --data-dir data/self_driving --output models/steering_model.h5
```

The pipeline balances the angle histogram, applies random pan, zoom and brightness, crops the
road region (rows 250–450), converts to YUV at 200×66 and saves the best validation model with
a loss plot.

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
```

## Safety

The car has no link-loss failsafe and the TCP links are unauthenticated. Test with the wheels
off the ground first and use a private network.

## Author

**Osama Zaki**

## Credits

- Driver file headers credit the Embedded Team and Abdallah Alnemr; the servo driver references
  [DeepBlueMbedded](https://www.deepbluembedded.com).
- STM32 HAL (STMicroelectronics) and CMSIS (Arm) keep their own licenses under
  `firmware/stm32/Drivers/`.
- [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2),
  [Ultralytics YOLO](https://github.com/ultralytics/ultralytics),
  [MediaPipe](https://github.com/google-ai-edge/mediapipe),
  [Vosk](https://alphacephei.com/vosk/).
- Traffic light and sign [dataset on Roboflow](https://universe.roboflow.com/naseer-2uxt8/traffic-lights-and-signs-fvuv2).
