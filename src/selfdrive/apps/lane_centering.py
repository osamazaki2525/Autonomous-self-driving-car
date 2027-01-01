"""Lane centering: predict a steering angle per frame and send it to the car."""

import argparse
import logging

import cv2

from ..cli import add_command_args, add_frame_args
from ..net.command_client import CommandClient
from ..net.frame_server import FrameServer
from ..perception.steering import SteeringPredictor
from ..protocol import Command


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="models/steering_model.h5")
    add_command_args(parser)
    add_frame_args(parser)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

    predictor = SteeringPredictor(args.model)
    with (
        FrameServer(args.listen_host, args.frame_port) as server,
        CommandClient(args.esp32_ip, args.command_port, greeting=Command.FORWARD) as client,
    ):
        client.connect(wait=True)
        for frame in server.frames():
            angle = predictor.predict(frame.image)
            client.send(f"{angle:.1f}")
            cv2.putText(
                frame.image,
                f"Predicted: {angle:.1f}  Car: {frame.angle}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )
            cv2.imshow("ESP32-CAM", frame.image)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
