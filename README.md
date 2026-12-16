# Smart Vision Assist for the Visually Impaired

A wearable Raspberry Pi that tells a blind user what's around them, where it is, and reads printed text aloud.

![Raspberry Pi](https://img.shields.io/badge/-Raspberry%20Pi-informational) ![Python](https://img.shields.io/badge/-Python-informational) ![OpenCV DNN](https://img.shields.io/badge/-OpenCV%20DNN-informational) ![MobileNet-SSD](https://img.shields.io/badge/-MobileNet--SSD-informational) ![Tesseract](https://img.shields.io/badge/-Tesseract-informational) ![Edge AI](https://img.shields.io/badge/-Edge%20AI-informational)

![Demo](docs/demo.gif)
<!-- TODO: record a 10–20 s demo and save it as docs/demo.gif -->

## Overview
Runs MobileNet-SSD on-device to recognise 20 everyday object classes and speaks short cues with direction ("person on your left", "car ahead, very close"). A single button gives on-demand control: press to hear everything in view, hold for 2 s to read text in front of the camera with OCR. Everything runs offline on the Pi and starts automatically on boot.

## Features
- On-device object detection (no internet needed)
- Direction (left / ahead / right) and proximity cues from bounding boxes
- Speech throttling: repeats an object only after 6 s unless it is very close
- Button: press = describe scene, hold = read text (Tesseract OCR)
- systemd service for headless auto-start

## Architecture
```mermaid
flowchart LR
  C[Camera] --> N[MobileNet-SSD]
  N --> P[Position + proximity]
  P --> T[Speech throttle]
  T --> S[espeak-ng -> earphone]
  B[Button] -- press --> D[Describe scene]
  B -- hold 2s --> O[OCR Tesseract]
  D & O --> S
```

## Hardware
- Raspberry Pi 4/5
- Camera (chest or glasses mount)
- Push button on GPIO17
- Earphone / bone-conduction headset
- Power bank

## Getting started
```bash
sudo apt install -y espeak-ng tesseract-ocr
python -m venv --system-site-packages .venv && source .venv/bin/activate
pip install -r requirements.txt
# put the MobileNet-SSD files in models/ (see models/README.md)
```
Auto-start: `sudo cp systemd/vision-assist.service /etc/systemd/system/ && sudo systemctl enable --now vision-assist`

## Usage
```bash
python assist.py --show       # with preview window while testing
python assist.py              # headless
```

## Project structure
```
assist.py                      main loop: detect, speak, button, OCR
models/                        MobileNet-SSD files (not committed)
systemd/vision-assist.service  boot service
```

## Design decisions
- **MobileNet-SSD over YOLO** for real-time speed on a Pi CPU without an accelerator.
- **Interrupt speech only for urgent cues** (very close objects); otherwise wait, so the user isn't flooded.
- Button callbacks only set a flag; work happens in the main loop, avoiding thread races with the camera.
- Fully offline so it works outdoors without connectivity.

## Testing
Manual: walk a fixed indoor route, count objects announced correctly vs missed; time from object appearing to speech.

## Results
<!-- TODO: fill with your own measurements after running the project -->
| Metric | Value |
|---|---|
| FPS on Raspberry Pi | _TODO_ |
| Announcement latency | _TODO_ |
| Correct announcements on test route | _TODO_ |
| OCR accuracy on printed page | _TODO_ |

## Challenges & what I learned
<!-- TODO: write 3–4 bullets in your own words: what broke, how you debugged it, what you'd do differently.
     Interviewers ask about this section more than any other. -->
-
-
-

## Future work
- Coral / Hailo accelerator + YOLO for more classes
- Distance from ultrasonic sensor or depth camera
- Currency note recognition

## Related
Part of my [embedded & AI project collections](https://github.com/YOUR_GITHUB_USERNAME/raspberry-pi-iot-projects): [Arduino](https://github.com/YOUR_GITHUB_USERNAME/arduino-projects) · [Raspberry Pi & IoT](https://github.com/YOUR_GITHUB_USERNAME/raspberry-pi-iot-projects) · [AI & ML](https://github.com/YOUR_GITHUB_USERNAME/ai-ml-projects)

## License
MIT
