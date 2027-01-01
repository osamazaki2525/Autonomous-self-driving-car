"""Stop for nearby cars, red lights and stop signs using YOLO and monocular depth.

Keys in the video window: Esc quits, any other key sends "forward" (manual resume).
"""

import argparse
import logging

import cv2

from ..cli import add_command_args, add_frame_args
from ..net.command_client import CommandClient
from ..net.frame_server import FrameServer
from ..perception.depth import MODEL_CONFIGS, DepthEstimator, colorize
from ..perception.detection import Detector, draw
from ..protocol import Command

TRAFFIC_CLASSES = {"red", "stop"}
VEHICLE_CLASSES = {"car"}


def decide(depth_values, threshold) -> Command:
    """The nearest object (largest inverse depth) decides."""
    return Command.STOP if max(depth_values) > threshold else Command.FORWARD


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--traffic-weights", default="models/yolov12_traffic_110.pt")
    parser.add_argument("--vehicle-weights", default="models/yolo12s.pt")
    parser.add_argument("--depth-checkpoint", default="models/depth_anything_v2_vits.pth")
    parser.add_argument("--depth-encoder", default="vits", choices=sorted(MODEL_CONFIGS))
    parser.add_argument("--depth-repo", help="path to a clone of Depth-Anything-V2")
    parser.add_argument("--threshold", type=float, default=4.0, help="relative depth, not metres")
    add_command_args(parser)
    add_frame_args(parser)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

    traffic = Detector(args.traffic_weights, confidence=0.7)
    vehicles = Detector(args.vehicle_weights, confidence=0.1)
    estimator = DepthEstimator(args.depth_checkpoint, args.depth_encoder, args.depth_repo)

    with (
        FrameServer(args.listen_host, args.frame_port) as server,
        CommandClient(args.esp32_ip, args.command_port, greeting=Command.FORWARD) as client,
    ):
        client.connect(wait=True)
        for frame in server.frames():
            image = frame.image
            targets = [d for d in vehicles.detect(image) if d.name in VEHICLE_CLASSES]
            targets += [d for d in traffic.detect(image) if d.name in TRAFFIC_CLASSES]
            if targets:
                depth = estimator.infer(image)
                values = [float(depth[d.center[1], d.center[0]]) for d in targets]
                client.send(decide(values, args.threshold))
                for detection, value in zip(targets, values):
                    draw(image, detection, [f"depth {value:.2f}"])
                    cv2.circle(image, detection.center, 2, (255, 0, 255), cv2.FILLED)
                cv2.imshow("Depth map", colorize(depth))
            cv2.imshow("Frame", image)
            key = cv2.waitKey(1) & 0xFF
            if key == 27:
                break
            if key != 255:
                client.send(Command.FORWARD)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
