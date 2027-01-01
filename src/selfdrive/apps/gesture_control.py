"""Drive the car with hand gestures seen by a camera. Press Esc to quit."""

import argparse
import logging

import cv2

from ..cli import add_command_args
from ..control.gestures import GestureTracker
from ..net.command_client import CommandClient


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default="0", help="webcam index or video stream URL")
    add_command_args(parser)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

    import mediapipe as mp

    source = int(args.source) if args.source.isdigit() else args.source
    capture = cv2.VideoCapture(source)
    if not capture.isOpened():
        parser.error(f"cannot open video source {args.source!r}")

    tracker = GestureTracker()
    status = ""
    with (
        mp.solutions.hands.Hands(
            max_num_hands=2, min_detection_confidence=0.5, min_tracking_confidence=0.5
        ) as hands,
        CommandClient(args.esp32_ip, args.command_port) as client,
    ):
        client.connect(wait=True)
        while True:
            ok, image = capture.read()
            if not ok:
                break
            image = cv2.flip(image, 1)
            results = hands.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            for landmarks, handedness in zip(
                results.multi_hand_landmarks or [], results.multi_handedness or []
            ):
                hand = handedness.classification[0].label
                mp.solutions.drawing_utils.draw_landmarks(
                    image, landmarks, mp.solutions.hands.HAND_CONNECTIONS
                )
                for gesture, command in tracker.update(hand, landmarks.landmark):
                    client.send(command)
                    status = f"{hand} {gesture}: {command.name}"
            cv2.putText(image, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.imshow("Gesture control", image)
            if cv2.waitKey(1) & 0xFF == 27:
                break
    capture.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
