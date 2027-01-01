# Autonomous Self-Driving Car Prototype

A small-scale car that combines **STM32 embedded control**, an **ESP32-CAM** video link and
**deep learning on a GPU laptop**: lane centering, obstacle and traffic-light stopping,
gesture and voice control, and ultrasonic driver-assistance features.

## Features

| Where it runs | Feature | Method |
|---|---|---|
| Laptop | Lane centering | CNN (PilotNet-style) predicts the steering angle |
| Laptop | Stop for cars, red lights, stop signs | YOLO + Depth Anything V2 |
| Laptop | Traffic sign distance estimate | YOLO + pinhole camera model |
| Laptop | Gesture control | MediaPipe Hands |
| Laptop | Voice control (Arabic / English) | Vosk, offline |
| STM32 | Distance-guarded manual driving | 6 × HC-SR04 ultrasonic sensors |
| STM32 | Obstacle avoidance, blind spot warning | Threshold logic with LEDs and buzzer |
| STM32 | Auto parking | Finite state machine |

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

## Credits

- Driver file headers credit the Embedded Team and Abdallah Alnemr; the servo driver references
  [DeepBlueMbedded](https://www.deepbluembedded.com).
- STM32 HAL (STMicroelectronics) and CMSIS (Arm) keep their own licenses under
  `firmware/stm32/Drivers/`.
- [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2),
  [Ultralytics YOLO](https://github.com/ultralytics/ultralytics),
  [MediaPipe](https://github.com/google-ai-edge/mediapipe),
  [Vosk](https://alphacephei.com/vosk/).
