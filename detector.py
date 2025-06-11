"""Run YOLO on a frame and return the best match for the target object."""
from dataclasses import dataclass

from ultralytics import YOLO


@dataclass
class Detection:
    label: str
    confidence: float
    box: tuple  # x1, y1, x2, y2 in pixels


class ObjectDetector:
    def __init__(self, weights, target, threshold):
        self.model = YOLO(weights)
        names = self.model.names
        self.class_ids = [i for i, name in names.items() if name == target]
        if not self.class_ids:
            raise ValueError(f"'{target}' is not a model class. Available: {sorted(names.values())}")
        self.threshold = threshold

    def detect(self, frame):
        """Return the most confident target detection, or None."""
        result = self.model.predict(frame, conf=self.threshold,
                                    classes=self.class_ids, verbose=False)[0]
        if len(result.boxes) == 0:
            return None
        best = max(result.boxes, key=lambda b: float(b.conf))
        return Detection(
            label=self.model.names[int(best.cls)],
            confidence=float(best.conf),
            box=tuple(int(v) for v in best.xyxy[0].tolist()),
        )
