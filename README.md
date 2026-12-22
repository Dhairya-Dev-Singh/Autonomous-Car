# Autonomous Car  /  UAMC

**Techfest, IIT Bombay · Semifinalist**  
A four-wheel miniature car with a printed chassis, servo steering and a camera looking forward from the rear of the car.

[Build journal](JOURNAL.md) · [Components](BOM.csv) · [3D model](hardware/) · [Circuit](docs/journal/circuit.webp) · [Video library](docs/media.md) · [Pi setup](docs/lane-following.md)

![Assembled car with the Pi, active cooler, wiring and camera support](docs/journal/assembled.webp)

## From the bench to the arena

| Mechanical assembly | Camera view | Lane estimate |
|:---:|:---:|:---:|
| ![Chassis](docs/journal/chassis.webp) | ![Crossing](docs/journal/track.webp) | ![Overlay](docs/journal/crossing.png) |
| [Printed parts and steering](JOURNAL.md#december-22-retrospective--modelling-the-car) | [Practice video](docs/journal/video/practice.mp4) | [Arena overlay](docs/journal/video/overlay.mp4) |

The Raspberry Pi processes the RealSense image. The lane detector samples bright markings across the road, fits curves and estimates where to steer. An ESP32 handles motor and servo signals through [DIRECT_V1](firmware/README.md).

The competition recordings show the earlier YOLO dashboard. This repository includes a standalone LaneAssist preview and an offline urban controller. Both let you inspect decisions without moving the car.

## Replay the project

From the repository root on Linux or macOS with Python 3 installed, run the following commands.

```sh
python3 -m venv .venv --system-site-packages
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=src python -m lane_follow --source docs/journal/video/plain.mp4 --headless --output outputs/preview.mp4
PYTHONPATH=src python -m urban docs/example.jsonl
```

The first replay writes a video and JSONL log. The second prints proposed commands. [Urban replay notes](docs/urban.md) explain the supplied observations and scripted manoeuvres.

## Mechanical design and wiring

[Browse individual STEP files](hardware/STEP_parts/) or [download grouped archives](hardware/) for 40 individual STEP parts from the DukeDoks DKS-Basic design, plus conversion and optimisation reports. Open the parts individually in a STEP-compatible CAD editor.

![Vehicle circuit concept including motor driver and cutoff](docs/journal/circuit.webp)

The illustration is a layout reference. Verify actual power rails and pin assignments before wiring.

## Rebuilding the car

- [BOM.csv](BOM.csv) lists parts and quantities for one build. [Amazon India price references](docs/prices.md) total USD 373.00 before the camera and shipping. The D455i price remains unconfirmed. Check model markings, ratings and dimensions before ordering.
- [Control diagram](docs/journal/circuit.svg) shows signal assignments. Confirm GPIO26 and the power wiring on the actual chassis. The firmware watchdog coasts after 250 ms without a drive command.
- [Build journal](JOURNAL.md) covers assembly, calibration and the timing issues visible in the recordings. The 81.7 hours are retrospective estimates.
- [Software guide](docs/README.md) covers the camera preview, test scope and upstream licence.
