# How the other features work

For lane centering see [lane-centering.md](lane-centering.md).

## Traffic lights, signs and stopping (`apps/depth_stop.py`)

Two YOLO models run on each frame: a custom one for traffic classes and a pretrained one for
cars. When a car, red light or stop sign is found, Depth Anything V2 estimates a depth map and
the value at the centre of each box is read. If the nearest one exceeds the threshold (4.0),
the car is told to stop, otherwise to go forward. The depth is relative, not in metres.

## Sign distance (`apps/sign_distance.py`)

Uses the pinhole camera model: `distance = real width x focal length / width in pixels`, with a
10 cm sign and a focal length of 320 px. It only displays the result.

## Gesture control (`control/gestures.py`)

MediaPipe returns 21 landmarks per hand. Simple geometric rules on those points recognise OK,
"rock" and fist. A command is sent once when a gesture appears, not on every frame.

## Voice control (`control/voice.py`)

Vosk transcribes speech offline, in Arabic or English. The text is searched for keywords and
the first match becomes a command.

## Manual modes and obstacle avoidance (STM32, `App/`)

Manual driving stops the car when the sensor facing the direction of travel reads too close.
Obstacle avoidance reverses for 3 s if the front is blocked, or turns away from the nearer side.
Blind spot detection sets the LEDs and buzzer by distance.

## Auto parking (STM32, `App/Src/parking.c`)

A state machine: find a space, align, reverse into it in up to two arcs, then straighten. Each
movement is timed, so results depend on speed, battery level and surface.
