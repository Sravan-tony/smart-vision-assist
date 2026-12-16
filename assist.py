"""Wearable vision assistant for visually impaired users (Raspberry Pi 4/5).

- Announces new objects with direction ("person on your left, very close").
- Press the button to hear everything currently in view.
- Long-press (2 s) to read printed text in front of the camera (Tesseract OCR).

python assist.py [--no-button] [--show]"""
import argparse
import subprocess
import time
from pathlib import Path

import cv2
import pytesseract

CLASSES = ["background", "aeroplane", "bicycle", "bird", "boat", "bottle", "bus", "car", "cat",
           "chair", "cow", "dining table", "dog", "horse", "motorbike", "person", "potted plant",
           "sheep", "sofa", "train", "monitor"]
MODELS = Path(__file__).parent / "models"
REPEAT_AFTER_S, MIN_CONF = 6, 0.55

ap = argparse.ArgumentParser()
ap.add_argument("--no-button", action="store_true")
ap.add_argument("--show", action="store_true", help="show preview window (debug)")
ap.add_argument("--button-pin", type=int, default=17)
args = ap.parse_args()

net = cv2.dnn.readNetFromCaffe(str(MODELS / "MobileNetSSD_deploy.prototxt"),
                               str(MODELS / "MobileNetSSD_deploy.caffemodel"))
speaker = None
last_said = {}
pending = None            # "describe" or "read"


def say(text, interrupt=False):
    global speaker
    if speaker is not None and speaker.poll() is None:
        if not interrupt:
            return
        speaker.terminate()
    print("say:", text)
    speaker = subprocess.Popen(["espeak-ng", "-s", "160", text])


def detect(frame):
    h, w = frame.shape[:2]
    net.setInput(cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)), 0.007843, (300, 300), 127.5))
    out = []
    for d in net.forward()[0, 0]:
        if d[2] < MIN_CONF:
            continue
        x1, y1, x2, y2 = (d[3:7] * [w, h, w, h]).astype(int)
        cx = (x1 + x2) / 2 / w
        where = "on your left" if cx < 0.33 else "on your right" if cx > 0.66 else "ahead"
        close = (x2 - x1) * (y2 - y1) / (w * h) > 0.25
        out.append((CLASSES[int(d[1])], where, close, float(d[2]), (x1, y1, x2, y2)))
    return out


def read_text(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    th = cv2.threshold(cv2.GaussianBlur(gray, (3, 3), 0), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    text = " ".join(pytesseract.image_to_string(th).split())
    say(text or "No text found", interrupt=True)


if not args.no_button:
    from gpiozero import Button
    btn = Button(args.button_pin, hold_time=2)
    held = False

    def on_release():
        global pending, held
        if not held:
            pending = "describe"
        held = False

    def on_hold():
        global pending, held
        held = True
        pending = "read"

    btn.when_released = on_release
    btn.when_held = on_hold

cap = cv2.VideoCapture(0)
say("Vision assist ready")
while True:
    ok, frame = cap.read()
    if not ok:
        time.sleep(0.2)
        continue
    if pending == "read":
        pending = None
        read_text(frame)
        continue
    objs = detect(frame)
    if pending == "describe":
        pending = None
        say(", ".join(f"{n} {w}" for n, w, *_ in objs) or "Nothing recognised", interrupt=True)
    for name, where, close, conf, _ in objs:
        key = f"{name}:{where}"
        if close or time.time() - last_said.get(key, 0) > REPEAT_AFTER_S:
            if time.time() - last_said.get(key, 0) > 2:
                say(f"{name} {where}" + (", very close" if close else ""), interrupt=close)
                last_said[key] = time.time()
    if args.show:
        for name, _, _, conf, (x1, y1, x2, y2) in objs:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"{name} {conf:.2f}", (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        cv2.imshow("assist", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
