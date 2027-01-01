"""Command-line options shared by the applications."""

import argparse
import os

from .protocol import COMMAND_PORT, FRAME_PORT


def add_command_args(parser: argparse.ArgumentParser) -> None:
    default = os.environ.get("ESP32_IP")
    parser.add_argument(
        "--esp32-ip",
        default=default,
        required=default is None,
        help="ESP32-CAM address (or set the ESP32_IP environment variable)",
    )
    parser.add_argument("--command-port", type=int, default=COMMAND_PORT)


def add_frame_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--listen-host", default="0.0.0.0", help="interface for incoming frames")
    parser.add_argument("--frame-port", type=int, default=FRAME_PORT)
