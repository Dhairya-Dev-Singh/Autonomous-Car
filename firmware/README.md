# ESP32 direct serial controller

The sketch in `uamc_car_esp32/` is derived from the supplied UAMC rev6 file.
It targets Arduino ESP32 core 3.x. ARM states, the A command, and RC takeover
are removed. The source in Downloads is unchanged.

## Serial protocol

115200 baud, newline terminated. Send drive commands at 20 Hz or faster.

| Command | Effect |
|---|---|
| `P` | Replies `P DIRECT_V1` |
| `D <steer> <throttle>` | Accepts values from -270 to 270, clamping outside values |
| `D 0 0` | Centres steering and stops the motor |
| `X` | Clears the command and stops the motor, without a latch |
| `G <tenths>` | Adjusts steering while stationary, clamped to calibrated limits |

Every 100 ms, telemetry is `T <ready> <servo_deg> <signed_pwm> <command_age_ms>`.
Ready means PWM initialization succeeded. It does not represent an ARM state.
The host should require the `DIRECT_V1` identity before sending nonzero throttle.

The motor starts at zero, stops after 250 ms without a fresh drive command,
and cannot drive if PWM initialization fails. Fresh commands can resume motion
after a timeout or X. Steering holds its last position on timeout.

## Preserved calibration

Servo GPIO18, forward GPIO26, reverse GPIO25, and driver enable GPIO33.
Servo limits are 50 / 85 / 120 degrees. The provided source labels GPIO26
unconfirmed. Check this against the actual wiring.

The motor map retains minimum PWM 100 and maximum PWM 255. Even a small
nonzero throttle above the deadband produces approximately 40% PWM.
Driver enable goes low at zero throttle and timeout, producing coasting.
The physical battery cutoff remains independent of this firmware.

## Integration status

The [Pi replay](../docs/urban.md) prints candidate D commands only. Its sign, scale and timing are unverified. X does not latch an emergency stop. Earlier Pi packages
expect A/X and S state messages, and are incompatible with DIRECT_V1.
Upload only for a controlled bench check with wheels raised. First check P,
zero throttle, steering direction, and command timeout before a driving run.
