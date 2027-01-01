"""Command alphabet and network defaults shared by every application.

These are the commands the laptop sends to the ESP32-CAM. They differ from the
STM32 UART commands; see docs/protocol.md.
"""

from enum import Enum

COMMAND_PORT = 12345  # ESP32-CAM listens, laptop connects
FRAME_PORT = 12346  # laptop listens, ESP32-CAM connects


class Command(str, Enum):
    FORWARD = "W"
    STOP = "Q"
    RIGHT = "P"
    LEFT = "A"
    CENTER = "H"
    LIGHT_ON = "E"
    LIGHT_OFF = "R"
