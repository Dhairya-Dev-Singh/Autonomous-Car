# Upstream source

Source: https://github.com/tsiggi/LaneAssist
Pinned commit: 3caa645cec932dd45d3c4ad3ea1608542ec3b8bb
VROOM - BFMC 2023 Competition Project; contributed by Christos-Alexandros Tsingiropoulos.

Only the detector, steering module, configuration and full upstream LICENSE were copied.
The license is titled MIT upstream but has custom wording; the exact terms are retained
in LICENSE and the source headers. No upstream videos or models are redistributed.

Local changes: constructors accept an explicit configuration path; rolling-average
history retains the configured number of entries (upstream popped at equality).
Our separate pipeline crops/resizes to 848x480, uses the whole crop for scan rows,
optionally corrects local contrast, applies the manual threshold each frame, and
returns invalid rather than a stale steering estimate when lane confidence is lost.
Upstream lane-change code remains unused. Steering is an image-derived estimate,
not a calibrated wheel angle or servo command.

Trailing whitespace in the vendored Python sources was normalized.

The [urban replay](../../urban.py) consumes the local pipeline output. Its manoeuvres are separate from upstream lane-change routines.
