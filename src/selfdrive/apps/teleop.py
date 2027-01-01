"""Send typed commands to the car (for bench testing). Type q to quit."""

import argparse
import logging

from ..cli import add_command_args
from ..net.command_client import CommandClient


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    add_command_args(parser)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

    with CommandClient(args.esp32_ip, args.command_port) as client:
        client.connect(wait=True)
        while True:
            try:
                text = input("command> ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if text == "q":
                break
            if text:
                client.send(text)


if __name__ == "__main__":
    main()
