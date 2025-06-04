"""Fine-tune a pretrained YOLO model on the objects the hand should grip."""
import argparse

from ultralytics import YOLO


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", required=True, help="YOLO dataset YAML")
    p.add_argument("--base", default="yolov8n.pt")
    p.add_argument("--epochs", type=int, default=50)
    p.add_argument("--imgsz", type=int, default=640)
    p.add_argument("--batch", type=int, default=16)
    args = p.parse_args()

    model = YOLO(args.base)
    model.train(data=args.data, epochs=args.epochs, imgsz=args.imgsz,
                batch=args.batch, name="robotic_hand")
    print("Best weights:", model.trainer.best)


if __name__ == "__main__":
    main()
