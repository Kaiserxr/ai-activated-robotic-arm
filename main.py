"""Watch the camera and close the hand when the target object is detected."""
import argparse

import cv2

from controller import GripController
from detector import ObjectDetector
from hand_client import DryRunHand, HandClient


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--weights", default="yolov8n.pt")
    p.add_argument("--target", default="bottle", help="class name to grip")
    p.add_argument("--threshold", type=float, default=0.6)
    p.add_argument("--camera", type=int, default=0)
    where = p.add_mutually_exclusive_group(required=True)
    where.add_argument("--hand", help="ESP32 IP address")
    where.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    detector = ObjectDetector(args.weights, args.target, args.threshold)
    hand = DryRunHand() if args.dry_run else HandClient(args.hand)
    controller = GripController(hand)
    camera = cv2.VideoCapture(args.camera)
    if not camera.isOpened():
        raise SystemExit(f"Cannot open camera {args.camera}")

    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                print("Camera stopped returning frames")
                break
            found = detector.detect(frame)
            controller.update(found is not None)
            if found:
                x1, y1, x2, y2 = found.box
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 200, 0), 2)
                cv2.putText(frame, f"{found.label} {found.confidence:.2f}", (x1, max(20, y1 - 8)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 0), 2)
            cv2.putText(frame, "CLOSED" if controller.closed else "OPEN", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            cv2.imshow("Robotic hand (q to quit)", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        if controller.closed:
            hand.release()
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
