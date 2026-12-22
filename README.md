# Autonomous Car

Map-free autonomous driving for the UAMC miniature car. This repository starts with a small, reviewable foundation. The earlier development workspace remains separate.

## Goals

- Detect the drivable lane from the forward camera.
- Estimate a lane-relative steering command.
- Stop for the competition's required signs, crossings, and obstacles.
- Keep perception and driving decisions on the Raspberry Pi.
- Keep low-level motor control on the ESP32.
- Exercise each behavior with recorded camera frames and simulation before hardware runs.

## Hardware

- Raspberry Pi with RealSense D455i forward camera.
- ESP32 motor and steering controller.
- Existing vehicle chassis, steering servo, and motor driver.
- A physical battery cutoff.

Pin assignments, camera geometry, and serial message format must be confirmed against the hardware currently in use before a hardware run.

## Initial milestones

1. Document the camera, motor driver, steering range, and Pi-to-ESP32 protocol.
2. Build a read-only camera preview and save a short sample recording.
3. Add lane detection and visualize the detected boundaries without sending motor commands.
4. Validate steering direction and low-speed lane keeping with the wheels raised first.
5. Add stop-sign, pedestrian-crossing, and obstacle behaviors one at a time.
6. Run complete track tests and record results.

## Repository layout

```text
docs/       Hardware notes, calibration, and test procedures
src/        Raspberry Pi perception and driving code
firmware/   ESP32 controller source and protocol notes
tests/      Offline tests using recorded or generated frames
```

## Development principles

- Keep secrets, videos, and model weights out of Git.
- Keep a camera-only preview mode that cannot command the motors.
- Make drive settings explicit and record calibration changes.
- Verify the actual ESP32 firmware protocol before changing Pi serial code.
- Treat simulator results and physical-track results as separate evidence.

## Status

ESP32 DIRECT_V1 and [lane preview](docs/lane-following.md) are separate from physical driving. The [urban replay](docs/urban.md) accepts observations or aligned RGB-D recordings and prints proposed commands. It includes experimental sign, signal, crossing and range cues plus scripted manoeuvres. Camera calibration, automatic scene decisions, actuator integration and track validation are pending.
