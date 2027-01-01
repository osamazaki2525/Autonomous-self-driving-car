"""Print everything received over TCP; use it to check the ESP32-CAM link."""

import argparse
import socket

from ..protocol import COMMAND_PORT


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=COMMAND_PORT)
    args = parser.parse_args(argv)

    with socket.create_server((args.host, args.port)) as server:
        print(f"Listening on {args.host}:{args.port}")
        while True:
            conn, address = server.accept()
            with conn:
                print(f"Connected by {address}")
                while data := conn.recv(1024):
                    print(data.decode(errors="replace"))


if __name__ == "__main__":
    main()
