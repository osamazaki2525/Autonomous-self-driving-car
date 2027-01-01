"""TCP server that receives JPEG frames from the ESP32-CAM.

Wire format (little-endian), repeated for every frame::

    [uint16 angle]  (only when has_angle=True)
    uint32 length
    <length bytes of JPEG>
"""

import logging
import socket
from collections.abc import Iterator
from dataclasses import dataclass

import cv2
import numpy as np

log = logging.getLogger(__name__)

MAX_FRAME_BYTES = 2_000_000


@dataclass
class Frame:
    image: np.ndarray  # BGR
    angle: int | None = None  # value reported by the ESP32-CAM


def recv_exact(conn: socket.socket, size: int) -> bytes:
    """Read exactly ``size`` bytes or raise ConnectionError."""
    data = bytearray()
    while len(data) < size:
        chunk = conn.recv(size - len(data))
        if not chunk:
            raise ConnectionError("connection closed")
        data += chunk
    return bytes(data)


def read_frame(conn: socket.socket, has_angle: bool) -> Frame | None:
    """Read one frame; return None if the JPEG cannot be decoded."""
    angle = int.from_bytes(recv_exact(conn, 2), "little") if has_angle else None
    size = int.from_bytes(recv_exact(conn, 4), "little")
    if not 0 < size <= MAX_FRAME_BYTES:
        raise ConnectionError(f"invalid frame length {size}")
    buffer = np.frombuffer(recv_exact(conn, size), dtype=np.uint8)
    image = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
    return None if image is None else Frame(image, angle)


class FrameServer:
    def __init__(self, host, port, has_angle=True, timeout=10.0):
        self.has_angle = has_angle
        self.timeout = timeout
        self._server = socket.create_server((host, port))
        self._server.settimeout(1.0)  # keeps Ctrl+C responsive
        self.port = self._server.getsockname()[1]
        log.info("Waiting for ESP32-CAM frames on %s:%d", host, self.port)

    def frames(self) -> Iterator[Frame]:
        """Yield frames forever, accepting a new connection after each disconnect."""
        while True:
            try:
                conn, address = self._server.accept()
            except TimeoutError:
                continue
            log.info("Camera connected from %s", address[0])
            with conn:
                conn.settimeout(self.timeout)
                try:
                    while True:
                        frame = read_frame(conn, self.has_angle)
                        if frame is not None:
                            yield frame
                except OSError as exc:
                    log.info("Camera disconnected (%s)", exc)

    def close(self) -> None:
        self._server.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
