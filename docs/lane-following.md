# BFMC lane-following baseline

We use [tsiggi/LaneAssist](https://github.com/tsiggi/LaneAssist), the VROOM BFMC 2023
contribution by Christos-Alexandros Tsingiropoulos. It uses scan-row brightness peaks,
lane-point clustering, polynomial curve fitting and a smoothed image-based steering
estimate. It needs no neural weights, CUDA, ROS, or stored track map. Source revision
and exact license are in `src/lane_follow/vendor/`.

## Install and preview

From the Autonomous-Car repository on the Pi:

```sh
python3 -m venv .venv --system-site-packages
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=src python -m lane_follow --source /dev/video4 --top 0.35 --bottom 0.70
```

Use the actual RGB device; `/dev/video4` was the previous camera node but may change.
For SDK RGB capture, with `pyrealsense2` already installed for your Pi OS:

```sh
PYTHONPATH=src python -m lane_follow --source realsense --top 0.35 --bottom 0.70
```

The window needs a local desktop session. Over SSH use headless capture:

```sh
PYTHONPATH=src python -m lane_follow --source /dev/video4 --headless --frames 300 --output outputs/camera_preview.mp4
```

Replay your recording:

```sh
PYTHONPATH=src python -m lane_follow --source recordings/track.mp4 --headless --output outputs/track_preview.mp4
```

Press Q to exit the window or Ctrl+C from the terminal. No serial port is opened;
none of these commands moves the car. Do not run two camera applications at once.

## Tuning

- `--top` / `--bottom`: fractions measured downward from the original image top.
  Keep the road and exclude chassis/wheels. Defaults are provisional for the old
  rear-mounted, forward-looking camera; inspect the cyan rectangle before use.
- `--threshold 170`: minimum brightness (0–255). Lower it for dim markings.
  The upstream detector also requires local contrast and appropriate line width;
  threshold alone cannot solve glare or incorrect lane geometry.
- `--lighting`: optional local contrast enhancement; compare with it disabled.
- `configs/laneassist.ini`: `peaks_min_width_455`, `peaks_max_width_455`,
  `bottom_width_455` and `top_width_455` require calibration. Width parameters are
  half-lane widths in the resized 848×480 crop, not centimetres.

JSONL output beside each video records frame index, processing time, confidence
scores, validity and steering. Upstream confidence scores are heuristic and may
exceed 100; they are not calibrated probabilities. Positive steering means the
image target is right of centre. It is not yet mapped to our servo/ESP32 command.
The output video uses source FPS; it is not a wall-clock latency measurement.

## Validation and remaining work

Six offline regression tests pass: centre/offset direction, both curve directions,
lane loss/reacquisition, manual threshold, vehicle crop and invalid input rejection.
Run them with `PYTHONPATH=src python -m unittest discover -s tests -v`.

A replay of the first 300 frames of upstream `highway.mp4` with top=.5, bottom=1
produced 80 confidence-accepted frames. This is a pipeline smoke test, not a lane
accuracy measurement or proof of successful driving. The upstream video is not
redistributed. No Raspberry Pi performance or physical-track validation was done.

Next: record our camera view, calibrate crop/line widths and review curve overlays;
then map steering to DIRECT_V1 and validate low-speed closed-loop control. This
baseline follows the lane surrounding the image centre; it does not select a
left/right traffic lane, detect signs/obstacles, or perform overtaking. Upstream
lane-change routines are not activated. RGB-only capture here does not supply depth.
