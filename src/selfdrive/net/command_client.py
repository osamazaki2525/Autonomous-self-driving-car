"""TCP client that sends newline-terminated commands to the ESP32-CAM."""

import logging
import socket
import time

log = logging.getLogger(__name__)


class CommandClient:
    """Keeps one connection open and reconnects when it drops.

    ``send`` is called from the processing loop, so a command always reflects the
    most recent frame; nothing is queued while the link is down.
    """

    def __init__(self, host, port, greeting=None, timeout=2.0, retry_interval=1.0):
        self.address = (host, port)
        self.greeting = greeting
        self.timeout = timeout
        self.retry_interval = retry_interval
        self._sock = None
        self._last_failure = float("-inf")

    def connect(self, wait=False) -> bool:
        """Open the connection. With ``wait=True`` keep retrying until it succeeds."""
        while self._sock is None:
            if wait or time.monotonic() - self._last_failure >= self.retry_interval:
                try:
                    self._sock = socket.create_connection(self.address, self.timeout)
                    log.info("Connected to %s:%d", *self.address)
                    if self.greeting is not None:
                        self._write(self.greeting)
                except OSError as exc:
                    log.warning("Cannot reach %s:%d (%s)", *self.address, exc)
                    self.close()
                    self._last_failure = time.monotonic()
            if not wait:
                break
            if self._sock is None:
                time.sleep(self.retry_interval)
        return self._sock is not None

    def send(self, message) -> bool:
        """Send one command; return False if it could not be delivered."""
        for _ in range(2):  # second attempt after a dropped connection
            if not self.connect():
                return False
            try:
                self._write(message)
                log.info("Sent %s", getattr(message, "value", message))
                return True
            except OSError as exc:
                log.warning("Send failed (%s), reconnecting", exc)
                self.close()
        return False

    def close(self) -> None:
        if self._sock is not None:
            self._sock.close()
            self._sock = None

    def _write(self, message) -> None:
        text = getattr(message, "value", message)
        self._sock.sendall(f"{text}\n".encode())

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
