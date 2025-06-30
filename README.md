# AI-Activated Robotic Arm

A camera watches for a chosen object, and a tendon-driven robotic hand closes when it appears. YOLO detects the object on a computer, which sends grip and release commands over Wi-Fi to an ESP32. One servo pulls the tendons that close all the fingers together.

## Setup

```
pip install -r requirements.txt
```

For the hand:

1. Install the ESP32Servo library in the Arduino IDE.
2. In `firmware/robotic_hand`, copy `secrets.example.h` to `secrets.h` and enter your Wi-Fi details.
3. Connect the servo signal wire to pin 18.
4. Set `OPEN_ANGLE` and `CLOSED_ANGLE` in `robotic_hand.ino` to suit your hand. Lower the closed angle if the strings over-tighten.
5. Upload the sketch and read the hand's IP address from the serial monitor (115200 baud).

## Usage

Test detection without the hardware:

```
python main.py --dry-run --target bottle
```

Control the hand:

```
python main.py --hand <ESP32 IP address> --target bottle
```

Press `q` in the camera window to quit. The hand opens on exit if it was closed.

To grip objects the pretrained model does not know, train on your own YOLO dataset, then pass the new file with `--weights`:

```
python train.py --data path/to/data.yaml
```

## How it decides

The hand closes after 5 detections in a row and opens after 15 frames without one, so a single bad frame cannot move it. A failed command is retried after 2 seconds.

The hand has no password or encryption. Use it only on a network you trust.

## Files

| File | Purpose |
|---|---|
| `main.py` | Camera loop and display |
| `detector.py` | YOLO object detection |
| `controller.py` | Decides when to grip or release |
| `hand_client.py` | Sends commands to the ESP32 |
| `train.py` | Trains YOLO on custom objects |
| `firmware/robotic_hand/` | ESP32 firmware |
