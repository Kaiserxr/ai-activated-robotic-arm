"""Turn a stream of per-frame detections into grip and release commands."""
import time


class GripController:
    """Act only after several agreeing frames, so one bad frame cannot move the hand."""

    def __init__(self, hand, grip_frames=5, release_frames=15, retry_seconds=2.0):
        self.hand = hand
        self.grip_frames = grip_frames
        self.release_frames = release_frames
        self.retry_seconds = retry_seconds
        self.closed = False
        self.seen = 0
        self.missed = 0
        self.next_attempt = 0.0

    def update(self, detected):
        if detected:
            self.seen += 1
            self.missed = 0
        else:
            self.missed += 1
            self.seen = 0

        should_grip = not self.closed and self.seen >= self.grip_frames
        should_release = self.closed and self.missed >= self.release_frames
        if not (should_grip or should_release) or time.monotonic() < self.next_attempt:
            return
        succeeded = self.hand.grip() if should_grip else self.hand.release()
        if succeeded:
            self.closed = should_grip
        else:
            self.next_attempt = time.monotonic() + self.retry_seconds
