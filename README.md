<!-- ironman-theme -->
<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:2B0000,50:8B0000,100:C62828&height=120&section=header" width="100%" alt="" />

<img src="https://raw.githubusercontent.com/Sravan-tony/Sravan-tony/main/assets/arc-reactor.svg" width="80" alt="Arc reactor" />

<h1>Smart Vision Assist for the Visually Impaired</h1>

A wearable Raspberry Pi that tells a blind user what's around them, where it is, and reads printed text aloud.

![Raspberry Pi](https://img.shields.io/badge/-Raspberry%20Pi-B71C1C?style=flat-square) ![Python](https://img.shields.io/badge/-Python-B71C1C?style=flat-square) ![OpenCV DNN](https://img.shields.io/badge/-OpenCV%20DNN-B71C1C?style=flat-square) ![MobileNet-SSD](https://img.shields.io/badge/-MobileNet--SSD-B71C1C?style=flat-square) ![Tesseract](https://img.shields.io/badge/-Tesseract-B71C1C?style=flat-square) ![Edge AI](https://img.shields.io/badge/-Edge%20AI-B71C1C?style=flat-square)

</div>

<!-- TODO: record a 10–20 s demo, save it as docs/demo.gif, then add this line here:
![Demo](docs/demo.gif) -->

## Mission briefing · Overview
Runs MobileNet-SSD on-device to recognise 20 everyday object classes and speaks short cues with direction ("person on your left", "car ahead, very close"). A single button gives on-demand control: press to hear everything in view, hold for 2 s to read text in front of the camera with OCR. Everything runs offline on the Pi and starts automatically on boot.

## Capabilities · Features
- On-device object detection (no internet needed)
- Direction (left / ahead / right) and proximity cues from bounding boxes
- Speech throttling: repeats an object only after 6 s unless it is very close
- Button: press = describe scene, hold = read text (Tesseract OCR)
- systemd service for headless auto-start

## Systems diagram · Architecture
```mermaid
flowchart TD
  C[Camera] --> N[MobileNet-SSD]
  N --> P[Position + proximity]
  P --> T[Speech throttle]
  T --> S[espeak-ng -> earphone]
  B[Button] -- press --> D[Describe scene]
  B -- hold 2s --> O[OCR Tesseract]
  D & O --> S
```

## Components · Hardware
- Raspberry Pi 4/5
- Camera (chest or glasses mount)
- Push button on GPIO17
- Earphone / bone-conduction headset
- Power bank

## Boot sequence · Getting started
```bash
sudo apt install -y espeak-ng tesseract-ocr
python -m venv --system-site-packages .venv && source .venv/bin/activate
pip install -r requirements.txt
# put the MobileNet-SSD files in models/ (see models/README.md)
```
Auto-start: `sudo cp systemd/vision-assist.service /etc/systemd/system/ && sudo systemctl enable --now vision-assist`

## Flight controls · Usage
```bash
python assist.py --show       # with preview window while testing
python assist.py              # headless
```

## Blueprint · Project structure
```
assist.py                      main loop: detect, speak, button, OCR
models/                        MobileNet-SSD files (not committed)
systemd/vision-assist.service  boot service
```

## Engineering notes · Design decisions
- **MobileNet-SSD over YOLO** for real-time speed on a Pi CPU without an accelerator.
- **Interrupt speech only for urgent cues** (very close objects); otherwise wait, so the user isn't flooded.
- Button callbacks only set a flag; work happens in the main loop, avoiding thread races with the camera.
- Fully offline so it works outdoors without connectivity.

## Diagnostics · Testing
Manual: walk a fixed indoor route, count objects announced correctly vs missed; time from object appearing to speech.

## Flight data · Results
<!-- TODO: fill with your own measurements after running the project -->
| Metric | Value |
|---|---|
| FPS on Raspberry Pi | _TODO_ |
| Announcement latency | _TODO_ |
| Correct announcements on test route | _TODO_ |
| OCR accuracy on printed page | _TODO_ |

## Debrief · Challenges & what I learned
<!-- TODO: write 3–4 bullets in your own words: what broke, how you debugged it, what you'd do differently.
     Interviewers ask about this section more than any other. -->
-
-
-

## Next upgrades · Future work
- Coral / Hailo accelerator + YOLO for more classes
- Distance from ultrasonic sensor or depth camera
- Currency note recognition

## Other suits · Related
Part of my [embedded & AI project collections](https://github.com/Sravan-tony/raspberry-pi-iot-projects): [Arduino](https://github.com/Sravan-tony/arduino-projects) · [Raspberry Pi & IoT](https://github.com/Sravan-tony/raspberry-pi-iot-projects) · [AI & ML](https://github.com/Sravan-tony/ai-ml-projects)

## License
MIT

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:C62828,50:8B0000,100:2B0000&height=80&section=footer" width="100%" alt="" />

</div>
