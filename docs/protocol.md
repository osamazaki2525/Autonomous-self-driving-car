# Communication protocol

## Camera to laptop (TCP 12346, laptop is the server)

Little-endian, repeated for each frame:

| Field | Size | Notes |
|---|---|---|
| angle | 2 bytes | Used by lane and depth modes. Omitted for `sign_distance` (unless `--with-angle`). |
| length | 4 bytes | JPEG size |
| payload | `length` bytes | JPEG, VGA (640×480) or larger for lane centering |

## Laptop to camera (TCP 12345, ESP32-CAM is the server)

ASCII, one command per line.

| Command | Meaning |
|---|---|
| `W` | forward |
| `Q` | stop |
| `P` | right |
| `A` | left |
| `H` | center steering |
| `E` / `R` | light on / off |
| number, e.g. `51.1` | steering angle in degrees (lane centering) |

## STM32 UART (USART1, 9600 8N1)

The STM32 echoes each byte and repeats the selected mode until another one arrives.

| Command | Mode |
|---|---|
| `F` / `B` | forward / backward with distance guard |
| `R` / `L` | turn right / left with distance guard |
| `G` / `H` | reverse right / reverse left |
| `S` | stop |
| `O` | obstacle avoidance |
| `D` | blind spot detection |
| `P` | auto parking |

## The two alphabets differ

Letters overlap with different meanings (`R` is *light off* from the laptop but *turn right*
on the STM32; `P` is *right* versus *auto parking*). Never forward laptop bytes to the STM32
unchanged. The ESP32-CAM firmware must translate them, and this repository has no STM32 command
for lights or for a numeric steering angle.
