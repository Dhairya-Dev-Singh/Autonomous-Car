#include <Arduino.h>
#include <cstdio>
#include <cstring>
/*
 * Direct serial controller, derived from the supplied UAMC rev6 sketch.
 * ESP32 Arduino core 3.x. See ../README.md for protocol and wiring.
 * No ARM handshake. Fresh D commands control the outputs directly.
 * Motor starts at zero. Command expiry after 250 ms stops output.
 */
// ================================ PINS ====================================
const int PIN_SERVO     = 18;  // MG995 signal (orange)
const int PIN_RPWM      = 26;  // BTS7960 RPWM  (forward)  -- NOT YET CONFIRMED: find the real pin and set it here
const int PIN_LPWM      = 25;  // BTS7960 LPWM  (reverse)  -- CONFIRMED by motor_pin_finder: GPIO25 = reverse
const int PIN_DRV_EN    = 33;  // drives R_EN + L_EN *through* the E-stop switch

// ===================== PWM (LEDC) CHANNEL PLAN ============================
// ESP32 LEDC channels come in pairs that share one timer, so channels in the same pair MUST
// share frequency/resolution. Servo gets pair 0/1 alone, the two motor inputs share pair 2/3.
const int CH_SERVO    = 0;
const int CH_RPWM     = 2;
const int CH_LPWM     = 3;
const int SERVO_HZ    = 50;
const int SERVO_BITS  = 14;     // 16384 ticks per 20 ms frame
const int MOTOR_HZ    = 1000;
const int MOTOR_BITS  = 8;      // duty 0..255

// ============================ COMMAND RANGE ===============================
const int CMD_MAX = 270;       // full scale of steer and thr in the D command

// ======================== STEERING CALIBRATION ============================
// Physical servo angles. These are SAFE PLACEHOLDERS: the old 0 / 155 made the servo push
// against the linkage's end stops. Find the real limits with `python3 car_link.py jog`
// (stop ~3 deg BEFORE the wheel reaches its stop) and paste the three numbers here.
const float SERVO_LEFT_DEG   = 50.0f;   // full left
const float SERVO_CENTER_DEG = 85.0f;   // straight
const float SERVO_RIGHT_DEG  = 120.0f;  // full right
const int   SERVO_US_MIN     = 500;     // 0 deg   -> 500 us   (same range as the old sketches)
const int   SERVO_US_MAX     = 2400;    // 180 deg -> 2400 us

// ============================ DRIVE MOTOR =================================
const int  MOTOR_MIN_PWM = 100;   // duty (0..255) where the car just starts to move. TUNE.
const int  MOTOR_MAX_PWM = 255;   // duty at thr = +-CMD_MAX = FULL power (0..255)
const int  THR_DEADBAND  = 6;     // |thr| below this (command units) = stop
const bool MOTOR_INVERT  = false; // flip if "forward" drives backward

// ============================== TIMING ====================================
const uint32_t CMD_TIMEOUT_MS    = 250;   // no D command -> motor stopped
const uint32_t OUTPUT_PERIOD_MS  = 5;     // actuator update tick (200 Hz)
const uint32_t STATUS_PERIOD_MS  = 100;   // status line to host (10 Hz)

bool pwmReady = false;
int cmdSteer = 0;
int cmdThr = 0;
bool haveCmd = false;
uint32_t lastCmdMs = 0;
float curDeg = SERVO_CENTER_DEG;
int curPwm = 0;

// ============================== OUTPUTS ===================================
void servoWriteUs(int us) {
  uint32_t duty = ((uint32_t)us * (1UL << SERVO_BITS)) / (1000000UL / SERVO_HZ);
  ledcWrite(PIN_SERVO, duty);
}

void servoWriteDeg(float deg) {  // absolute physical angle, 0..180
  deg = constrain(deg, 0.0f, 180.0f);
  int us = SERVO_US_MIN + (int)(deg * (SERVO_US_MAX - SERVO_US_MIN) / 180.0f + 0.5f);
  servoWriteUs(us);
  curDeg = deg;
}

void setSteer(int s) {  // s in [-CMD_MAX, CMD_MAX], always inside [SERVO_LEFT_DEG, SERVO_RIGHT_DEG]
  s = constrain(s, -CMD_MAX, CMD_MAX);
  float n = (float)s / (float)CMD_MAX;  // -1 .. +1
  float deg;
  if (n < 0) deg = SERVO_CENTER_DEG + n * (SERVO_CENTER_DEG - SERVO_LEFT_DEG);
  else       deg = SERVO_CENTER_DEG + n * (SERVO_RIGHT_DEG - SERVO_CENTER_DEG);
  servoWriteDeg(deg);
}

// Both PWM inputs low with the driver enabled = both low-side FETs on = short brake.
// (Driver disabled, EN low = outputs high-Z = coast.)
void motorStop() {
  ledcWrite(PIN_RPWM, 0);
  ledcWrite(PIN_LPWM, 0);
  curPwm = 0;
}

void setMotor(int thr) {  // thr in [-CMD_MAX, CMD_MAX]
  thr = constrain(thr, -CMD_MAX, CMD_MAX);
  if (MOTOR_INVERT) thr = -thr;
  if (abs(thr) < THR_DEADBAND) {
    motorStop();
    return;
  }
  bool fwd = thr > 0;
  int mag = abs(thr);
  int pwm = MOTOR_MIN_PWM + (int)((long)(MOTOR_MAX_PWM - MOTOR_MIN_PWM) * mag / CMD_MAX);
  pwm = constrain(pwm, 0, MOTOR_MAX_PWM);
  if (fwd) {                       // switch the idle side off first, then drive
    ledcWrite(PIN_LPWM, 0);
    ledcWrite(PIN_RPWM, pwm);
  } else {
    ledcWrite(PIN_RPWM, 0);
    ledcWrite(PIN_LPWM, pwm);
  }
  curPwm = fwd ? pwm : -pwm;
}

// STOP clears the current command. A new D command can drive immediately.
void stopCommand() {
  digitalWrite(PIN_DRV_EN, LOW);
  motorStop();
  haveCmd = false;
  cmdSteer = cmdThr = 0;
}

void handleLine(const char* s) {
  int a = 0, b = 0;
  char extra;
  if (sscanf(s, "D %d %d %c", &a, &b, &extra) == 2) {
    if (!pwmReady) return;
    cmdSteer = constrain(a, -CMD_MAX, CMD_MAX);
    cmdThr = constrain(b, -CMD_MAX, CMD_MAX);
    lastCmdMs = millis();
    haveCmd = true;
  } else if (strcmp(s, "X") == 0) {
    stopCommand();
  } else if (strcmp(s, "P") == 0) {
    Serial.println("P DIRECT_V1");
  } else if (sscanf(s, "G %d %c", &a, &extra) == 1) {
    if (pwmReady && curPwm == 0 && (!haveCmd || abs(cmdThr) < THR_DEADBAND)) {
      stopCommand();
      servoWriteDeg(constrain(a / 10.0f, SERVO_LEFT_DEG, SERVO_RIGHT_DEG));
    }
  }
}

void readHost() {
  static char    lineBuf[40];
  static uint8_t lineLen = 0;
  static bool    overflow = false;
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') {
      if (!overflow && lineLen > 0) {
        lineBuf[lineLen] = 0;
        handleLine(lineBuf);
      }
      lineLen = 0;
      overflow = false;
    } else if (lineLen < sizeof(lineBuf) - 1) {
      lineBuf[lineLen++] = c;
    } else {
      overflow = true;  // too long: ignore the rest of this line
    }
  }
}

void setup() {
  pinMode(PIN_DRV_EN, OUTPUT);
  digitalWrite(PIN_DRV_EN, LOW);
  Serial.begin(115200);
  bool ok = true;
  ok &= ledcAttachChannel(PIN_SERVO, SERVO_HZ, SERVO_BITS, CH_SERVO);
  ok &= ledcAttachChannel(PIN_RPWM, MOTOR_HZ, MOTOR_BITS, CH_RPWM);
  ok &= ledcAttachChannel(PIN_LPWM, MOTOR_HZ, MOTOR_BITS, CH_LPWM);
  pwmReady = ok;
  motorStop();
  if (pwmReady) setSteer(0);
  Serial.println(ok ? "R DIRECT_V1" : "E PWM_ATTACH_FAILED");
}

void loop() {
  readHost();
  const uint32_t now = millis();
  static uint32_t lastOut = 0;
  if (now - lastOut >= OUTPUT_PERIOD_MS) {
    lastOut = now;
    if (!pwmReady || !haveCmd || now - lastCmdMs >= CMD_TIMEOUT_MS) {
      stopCommand();
    } else {
      setSteer(cmdSteer);
      setMotor(cmdThr);
      digitalWrite(PIN_DRV_EN, curPwm != 0 ? HIGH : LOW);
    }
  }
  static uint32_t lastStatus = 0;
  if (now - lastStatus >= STATUS_PERIOD_MS) {
    lastStatus = now;
    // New prefix avoids interpreting ready/idle as old ARM states.
    Serial.printf("T %d %.1f %d %lu\n", pwmReady ? 1 : 0,
                  curDeg, curPwm, (unsigned long)(now - lastCmdMs));
  }
}
