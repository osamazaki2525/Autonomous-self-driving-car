import socket
import threading

import cv2
import numpy as np
import pytest

from selfdrive.net.command_client import CommandClient
from selfdrive.net.frame_server import FrameServer, read_frame
from selfdrive.protocol import Command


def jpeg():
    return cv2.imencode(".jpg", np.full((480, 640, 3), 128, np.uint8))[1].tobytes()


@pytest.mark.parametrize("has_angle", [True, False])
def test_frame_server_receives_fragmented_frames(has_angle):
    payload = jpeg()
    head = (62).to_bytes(2, "little") if has_angle else b""
    message = head + len(payload).to_bytes(4, "little") + payload

    with FrameServer("127.0.0.1", 0, has_angle=has_angle) as server:

        def camera():
            with socket.create_connection(("127.0.0.1", server.port)) as conn:
                for start in range(0, len(message) * 2, 7):
                    conn.sendall((message * 2)[start : start + 7])

        thread = threading.Thread(target=camera)
        thread.start()
        frames = server.frames()
        for _ in range(2):
            frame = next(frames)
            assert frame.image.shape == (480, 640, 3)
            assert frame.angle == (62 if has_angle else None)
        thread.join()


def test_oversized_frame_is_rejected():
    left, right = socket.socketpair()
    with left, right:
        left.sendall((10**9).to_bytes(4, "little"))
        with pytest.raises(ConnectionError):
            read_frame(right, has_angle=False)


def test_command_client_sends_greeting_and_commands():
    with socket.create_server(("127.0.0.1", 0)) as server:
        port = server.getsockname()[1]
        with CommandClient("127.0.0.1", port, greeting=Command.FORWARD) as client:
            assert client.send(Command.STOP)
            assert client.send("51.1")
        conn, _ = server.accept()
        with conn:
            received = b""
            while chunk := conn.recv(64):
                received += chunk
    assert received == b"W\nQ\n51.1\n"


def test_command_client_reports_unreachable_car():
    with socket.create_server(("127.0.0.1", 0)) as server:
        port = server.getsockname()[1]
    assert CommandClient("127.0.0.1", port, timeout=0.5).send(Command.STOP) is False
