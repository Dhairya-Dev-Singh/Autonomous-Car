# Urban driving replay

Install the [preview dependencies](lane-following.md), then run from the repository root.

~~~sh
PYTHONPATH=src python -m urban docs/example.jsonl
~~~

Each output line gives time, decision and a hypothetical DIRECT_V1 command. The program has no serial output. Never pipe the output to a controller. Replay has no real-time pacing, device handshake or live sensor watchdog.

## Inputs

Use one JSON object per line. Supply monotonic time in seconds, front clearance in metres and steer in [-1,1] (positive image right). Alternatively supply rgb (image path) and depth (aligned H×W floating point NumPy .npy file in metres) relative to the working directory. These replace manual steering and range with LaneAssist and a central depth percentile. Capture and alignment are external. The existing RGB preview alone cannot provide depth.

RGB mode proposes stop signs from red polygons, signals from small coloured blobs and crossings from white stripes. Glare, scale and clutter can confuse them. Red persists until green. A new stop or crossing requests a two-second hold. A visible crossing needs crossing_clear=true. Set pedestrian or moving_obstacle true to yield. These occupancy flags require external observations. Front clearance at or below 0.45 m or insufficient depth stops the preview. A time gap over 250 ms, backwards time or estop=true latches a stop until restart. All constants are illustrative.

Send action once on a clear follow frame. Values are roundabout, park, pass, left or right. Supply path_clear=true on every manoeuvre frame. Left and right model detour choices. Segments pause during holds and parking ends stopped. Actions during holds or another plan are ignored. The plans assume continuous lane visibility. They lack gap selection, exit counting, parking-space detection, rear/side sensing, odometry and feedback. No automatic route or surprise-rule interpretation is provided.

## Before physical integration

Record camera geometry, actual steering sign and limits, GPIO26 wiring, stopping distance and cutoff behaviour. Validate perception against labelled track sequences and measure Pi latency. A future live adapter needs identity and ready checks, stale-frame protection, independent emergency stop and verified actuator mapping. See [firmware](../firmware/README.md). No competition compliance or measured performance is claimed.
