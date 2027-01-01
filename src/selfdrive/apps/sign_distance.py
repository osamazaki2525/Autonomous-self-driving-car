"""Detect traffic signs and estimate their distance from their width (display only).

Expects frames without the angle prefix unless --with-angle is given.
"""

import argparse
import logging

import cv2

from ..cli import add_frame_args
from ..net.frame_server import FrameServer
from ..perception.detection import Detector, draw
from ..perception.distance import FOCAL_LENGTH_PX, SIGN_WIDTH_CM, distance_cm


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--sign-weights", default="models/yolov12n_traffic2.pt")
    parser.add_argument("--vehicle-weights", default="models/yolo11n.pt")
    parser.add_argument("--sign-width-cm", type=float, default=SIGN_WIDTH_CM)
    parser.add_argument("--focal-px", type=float, default=FOCAL_LENGTH_PX)
    parser.add_argument("--stop-distance-cm", type=float, default=53.0)
    parser.add_argument("--with-angle", action="store_true")
    add_frame_args(parser)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

    signs = Detector(args.sign_weights)
    vehicles = Detector(args.vehicle_weights)

    with FrameServer(args.listen_host, args.frame_port, has_angle=args.with_angle) as server:
        for frame in server.frames():
            image = frame.image
            sign_hits = signs.detect(image)
            car_hits = [d for d in vehicles.detect(image) if d.name == "car"]
            for hit in sign_hits:
                if hit.width <= 0:
                    continue
                distance = distance_cm(hit.width, args.sign_width_cm, args.focal_px)
                lines = [f"{distance:.0f} cm"]
                if distance < args.stop_distance_cm:
                    lines.append("STOP CAR")
                draw(image, hit, lines)
            for hit in car_hits:
                draw(image, hit)
            cv2.imshow("ESP32-CAM", image)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
