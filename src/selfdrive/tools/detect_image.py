"""Run a YOLO model on one image and show or save the result."""

import argparse

import cv2

from ..perception.detection import Detector, draw


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image")
    parser.add_argument("--weights", default="models/yolo12n_combined.pt")
    parser.add_argument("--confidence", type=float, default=0.5)
    parser.add_argument("--output", help="save here instead of opening a window")
    args = parser.parse_args(argv)

    image = cv2.imread(args.image)
    if image is None:
        parser.error(f"cannot read image {args.image!r}")
    for detection in Detector(args.weights, args.confidence).detect(image):
        draw(image, detection)
    if args.output:
        cv2.imwrite(args.output, image)
    else:
        cv2.imshow("Detections", image)
        cv2.waitKey(0)


if __name__ == "__main__":
    main()
