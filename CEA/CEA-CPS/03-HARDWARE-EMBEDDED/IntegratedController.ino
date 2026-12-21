/* IntegratedController.ino — optimized, non-blocking
   - Sensors: DHT11 x2, DS18B20 x2, pH (A1), TDS (A6), MICS-4514 (A2), Float switch (digital input on A0)
   - Actuators: Toggle (D6), Button pulse (D7), Modes pins D8..D13 (one active), Pump PWM D5, Thyristor control (D A3)
   - Non-blocking scheduling using millis(), sensor-specific intervals
   - Serial CSV output (stable field order)

   Note:
   This firmware matches the server-side CSV mapping in `app.py`.
*/

#include <DHT.h>
#include <OneWire.h>
#include <DallasTemperature.h>

#define DHT1_PIN 3
#define DHT2_PIN 9
#define DHTTYPE DHT11
#define DS1_PIN 2
#define DS2_PIN 4
#define PH_PIN A1
#define GAS_PIN A2
#define FLOAT_PIN A0
#define TDS_PIN A6
#define VREF 5.0

DHT dht1(DHT1_PIN, DHTTYPE), dht2(DHT2_PIN, DHTTYPE);
OneWire ow1(DS1_PIN), ow2(DS2_PIN);
DallasTemperature ds1(&ow1), ds2(&ow2);

#define PIN_TOGGLE 6
#define PIN_BUTTON 7
int PIN_MODES[] = {8, 9, 10, 11, 12, 13};
#define NUM_MODES 6
#define PUMP_PIN 5
#define THYRISTOR_PIN A3

// pH buffer — moving average
#define PH_BUFFER_SIZE 10
int phBuffer[PH_BUFFER_SIZE];
int phIndex = 0;
bool phBufferFilled = false;

// timings
unsigned long lastDHTread = 0;
const unsigned long DHT_INTERVAL = 2000; // DHT11 minimum ~2s
unsigned long lastDSread = 0;
const unsigned long DS_INTERVAL = 1000;
unsigned long lastADread = 0;
const unsigned long AD_INTERVAL = 400; // ADC sensors faster
unsigned long lastSerialEmit = 0;
const unsigned long SERIAL_INTERVAL = 500; // send every 500ms

// pump
bool pump_running = false;
int pump_speed = 128; // 0..255

// mode data stored on Arduino for fallback
enum ModeType { MODE_OFF, MODE_ON, MODE_TIMER, MODE_SENSOR };
ModeType mode_types[NUM_MODES];
unsigned long mode_timer_until[NUM_MODES];
float mode_sensor_min[NUM_MODES];
float mode_sensor_max[NUM_MODES];
int mode_sensor_select[NUM_MODES];

// -------------------- Light state (placeholder) --------------------
// Server sends LIGHT_SET commands:
//   LIGHT_SET_<plank>_<UV>_<cldW>_<HW>_<R>_<FR>_<BtmB>_<BtmS>
// For now we store values; later you will map them to PWM pins / external dimmer driver.
#define LIGHT_PLANKS_COUNT 5
#define LIGHT_CHANNELS_COUNT 7
int light_pwm[LIGHT_PLANKS_COUNT][LIGHT_CHANNELS_COUNT]; // 0..255

// pH calibration points (voltage->pH) — keep existing points
struct PHPoint { float voltage; float pH; };
PHPoint phPoints[] = { {2.00, 9.50}, {2.70, 6.89}, {3.20, 4.01} };
int numPHPoints = sizeof(phPoints) / sizeof(phPoints[0]);

float voltageToPH(float V) {
  if (V <= phPoints[0].voltage) return phPoints[0].pH;
  if (V >= phPoints[numPHPoints - 1].voltage) return phPoints[numPHPoints - 1].pH;
  for (int i = 0; i < numPHPoints - 1; i++) {
    float v0 = phPoints[i].voltage, p0 = phPoints[i].pH;
    float v1 = phPoints[i + 1].voltage, p1 = phPoints[i + 1].pH;
    if (V >= v0 && V <= v1) return p0 + (p1 - p0) * (V - v0) / (v1 - v0);
  }
  return NAN;
}

float compensatePH_Nernst(float pHraw, float tempC) {
  return pHraw + (tempC - 25.0) * 0.03;
}

float calcVpd(float T, float RH) {
  float es = 0.6108 * exp((17.27 * T) / (T + 237.3));
  return es * (1 - RH / 100.0);
}

// TDS/EC conversion (example polynomial) — tune per your sensor
float voltageToEC(float v, float tempC) {
  float ec = (133.42 * v * v * v) - (255.86 * v * v) + (857.39 * v);
  ec = ec * (1.0 + 0.02 * (tempC - 25.0));
  return ec; // uS/cm
}

float ecToTDS(float ec) { return ec * 0.5; }

// non-blocking serial read
String readSerialCmd() {
  if (Serial.available()) {
    String s = Serial.readStringUntil('\n');
    s.trim();
    return s;
  }
  return "";
}

void safeDigitalWrite(int pin, uint8_t val) {
  // avoid overwriting analog-sensor pins accidentally
  if (pin == PH_PIN || pin == GAS_PIN || pin == TDS_PIN || pin == FLOAT_PIN) return;
  pinMode(pin, OUTPUT);
  digitalWrite(pin, val);
}

void applyModes(float pHval, float tds_val, float temp_avg) {
  unsigned long now = millis();
  for (int i = 0; i < NUM_MODES; i++) {
    switch (mode_types[i]) {
      case MODE_OFF: digitalWrite(PIN_MODES[i], LOW); break;
      case MODE_ON: digitalWrite(PIN_MODES[i], HIGH); break;
      case MODE_TIMER:
        if (now < mode_timer_until[i]) digitalWrite(PIN_MODES[i], HIGH);
        else digitalWrite(PIN_MODES[i], LOW);
        break;
      case MODE_SENSOR: {
        float v = 0;
        if (mode_sensor_select[i] == 1) v = pHval;
        else if (mode_sensor_select[i] == 2) v = tds_val;
        else if (mode_sensor_select[i] == 3) v = temp_avg;
        if (v >= mode_sensor_min[i] && v <= mode_sensor_max[i]) digitalWrite(PIN_MODES[i], HIGH);
        else digitalWrite(PIN_MODES[i], LOW);
      } break;
    }
  }
}

void setup() {
  Serial.begin(115200);
  dht1.begin(); dht2.begin();
  ds1.begin(); ds2.begin();

  pinMode(PIN_TOGGLE, OUTPUT); digitalWrite(PIN_TOGGLE, LOW);
  pinMode(PIN_BUTTON, OUTPUT); digitalWrite(PIN_BUTTON, LOW);
  for (int i = 0; i < NUM_MODES; i++) {
    pinMode(PIN_MODES[i], OUTPUT);
    digitalWrite(PIN_MODES[i], LOW);
    mode_types[i] = MODE_OFF;
    mode_timer_until[i] = 0;
    mode_sensor_select[i] = 0;
    mode_sensor_min[i] = 0;
    mode_sensor_max[i] = 999999;
  }
  pinMode(PUMP_PIN, OUTPUT); analogWrite(PUMP_PIN, 0);
  pinMode(THYRISTOR_PIN, OUTPUT); digitalWrite(THYRISTOR_PIN, LOW);
  pinMode(FLOAT_PIN, INPUT_PULLUP);

  // init ph buffer
  for (int i = 0; i < PH_BUFFER_SIZE; i++) phBuffer[i] = analogRead(PH_PIN);
  phIndex = 0; phBufferFilled = true;

  // init light PWM placeholders
  for (int p = 0; p < LIGHT_PLANKS_COUNT; p++) {
    for (int i = 0; i < LIGHT_CHANNELS_COUNT; i++) {
      light_pwm[p][i] = 0;
    }
  }
}

void loop() {
  unsigned long now = millis();

  static float t1 = NAN, h1 = NAN, t2 = NAN, h2 = NAN, w1 = NAN, w2 = NAN, w_avg = NAN;

  // DHT (slow)
  if (now - lastDHTread >= DHT_INTERVAL) {
    float nt1 = dht1.readTemperature(); float nh1 = dht1.readHumidity();
    float nt2 = dht2.readTemperature(); float nh2 = dht2.readHumidity();
    if (!isnan(nt1)) t1 = nt1; if (!isnan(nh1)) h1 = nh1;
    if (!isnan(nt2)) t2 = nt2; if (!isnan(nh2)) h2 = nh2;
    lastDHTread = now;
  }

  // DS18B20
  if (now - lastDSread >= DS_INTERVAL) {
    ds1.requestTemperatures(); ds2.requestTemperatures();
    float nw1 = ds1.getTempCByIndex(0); float nw2 = ds2.getTempCByIndex(0);
    if (!isnan(nw1)) w1 = nw1; if (!isnan(nw2)) w2 = nw2;
    if (!isnan(w1) && !isnan(w2)) w_avg = (w1 + w2) / 2.0;
    else if (!isnan(w1)) w_avg = w1;
    else if (!isnan(w2)) w_avg = w2;
    lastDSread = now;
  }

  // ADC sensors (pH, TDS, Gas, Float) - faster
  if (now - lastADread >= AD_INTERVAL) {
    // pH buffer
    int rawPH = analogRead(PH_PIN);
    phBuffer[phIndex] = rawPH; phIndex = (phIndex + 1) % PH_BUFFER_SIZE;
    if (phIndex == 0) phBufferFilled = true;

    // compute pH avg
    float phAvgADC = 0;
    if (phBufferFilled) { long s = 0; for (int i = 0; i < PH_BUFFER_SIZE; i++) s += phBuffer[i]; phAvgADC = (float)s / PH_BUFFER_SIZE; }
    else phAvgADC = analogRead(PH_PIN);

    float phVoltage = phAvgADC * VREF / 1023.0;
    float pHraw = voltageToPH(phVoltage);
    float pHcomp = isnan(w_avg) ? pHraw : compensatePH_Nernst(pHraw, w_avg);

    int tdsADC = analogRead(TDS_PIN);
    float tdsV = tdsADC * VREF / 1023.0;
    float ec = voltageToEC(tdsV, isnan(w_avg) ? 25.0 : w_avg);
    float tds_ppm = ecToTDS(ec);

    int gasADC = analogRead(GAS_PIN);
    float gasV = gasADC * VREF / 1023.0;

    int floatRaw = digitalRead(FLOAT_PIN);
    bool floatTriggered = (floatRaw == LOW);

    // apply ARM-side modes
    applyModes(pHcomp, tds_ppm, w_avg);

    // pump PWM
    if (pump_running) analogWrite(PUMP_PIN, pump_speed); else analogWrite(PUMP_PIN, 0);

    // emit on serial periodically
    if (now - lastSerialEmit >= SERIAL_INTERVAL) {
      int toggleState = digitalRead(PIN_TOGGLE);
      int thy = digitalRead(THYRISTOR_PIN);
      int activeMode = -1;
      for (int i = 0; i < NUM_MODES; i++) if (digitalRead(PIN_MODES[i]) == HIGH) { activeMode = i; break; }

      // CSV order:
      // t1,h1,vpd1,w1,t2,h2,vpd2,w2,w_avg, phADC,phV,pH,
      // tdsADC,tdsV,ec,tds_ppm, gasADC,gasV, floatTrig,
      // pump_run,pump_speed, thy, toggle, activeMode
      auto fmt = [](float v) -> String { if (isnan(v)) return String("-999"); else return String(v, 3); };

      String out = "";
      out += fmt(t1); out += ","; out += fmt(h1); out += ","; out += fmt(calcVpd(t1, h1)); out += ","; out += fmt(w1); out += ",";
      out += fmt(t2); out += ","; out += fmt(h2); out += ","; out += fmt(calcVpd(t2, h2)); out += ","; out += fmt(w2); out += ",";
      out += fmt(w_avg); out += ",";

      out += String((int)phAvgADC); out += ","; out += fmt(phVoltage); out += ","; out += fmt(pHcomp); out += ",";

      out += String((int)tdsADC); out += ","; out += fmt(tdsV); out += ","; out += fmt(ec); out += ","; out += fmt(tds_ppm); out += ",";

      out += String((int)gasADC); out += ","; out += fmt(gasV); out += ",";

      out += String(floatTriggered ? 1 : 0); out += ",";
      out += String(pump_running ? 1 : 0); out += ",";
      out += String(pump_speed); out += ",";

      out += String(thy); out += ","; out += String(toggleState); out += ","; out += String(activeMode);

      Serial.println(out);
      lastSerialEmit = now;
    }

    lastADread = now;
  }

  // handle serial commands (non-blocking)
  String cmd = readSerialCmd();
  if (cmd.length() > 0) {
    if (cmd == "TOGGLE_ON") digitalWrite(PIN_TOGGLE, HIGH);
    else if (cmd == "TOGGLE_OFF") digitalWrite(PIN_TOGGLE, LOW);
    else if (cmd == "BUTTON") { digitalWrite(PIN_BUTTON, HIGH); delay(100); digitalWrite(PIN_BUTTON, LOW); }
    else if (cmd.startsWith("MODE_")) {
      int m = cmd.substring(5).toInt();
      if (m >= 0 && m < NUM_MODES) {
        for (int i = 0; i < NUM_MODES; i++) digitalWrite(PIN_MODES[i], (i == m) ? HIGH : LOW);
      }
    }
    else if (cmd.startsWith("PIN")) {
      int u = cmd.indexOf('_');
      if (u > 3) {
        int pin = cmd.substring(3, u).toInt();
        String act = cmd.substring(u + 1);
        bool turnOn = (act == "ON");
        bool isModePin = false;
        int modeIdx = -1;
        for (int i = 0; i < NUM_MODES; i++) {
          if (PIN_MODES[i] == pin) { isModePin = true; modeIdx = i; break; }
        }

        if (isModePin) {
          // Important:
          // Our loop() periodically calls applyModes() which overwrites PIN_MODES pins
          // based on `mode_types[]`. So when server sends PINx_ON/OFF we must also
          // update mode_types to make the command "stick".
          mode_types[modeIdx] = turnOn ? MODE_ON : MODE_OFF;
          digitalWrite(PIN_MODES[modeIdx], turnOn ? HIGH : LOW);
        } else {
          // For non-mode pins, do a plain digital write.
          if (turnOn) safeDigitalWrite(pin, HIGH);
          else safeDigitalWrite(pin, LOW);
        }
      }
    }
    else if (cmd == "PUMP_START") pump_running = true;
    else if (cmd == "PUMP_STOP") pump_running = false;
    else if (cmd.startsWith("PUMP_SPEED_")) pump_speed = constrain(cmd.substring(11).toInt(), 0, 255);
    else if (cmd == "THYRISTOR_ON") digitalWrite(THYRISTOR_PIN, HIGH);
    else if (cmd == "THYRISTOR_OFF") digitalWrite(THYRISTOR_PIN, LOW);
    else if (cmd.startsWith("MODETIMER_")) {
      // MODETIMER_<idx>_<ms>
      int a = cmd.indexOf('_');
      int b = cmd.indexOf('_', a + 1);
      if (b > 0) {
        int idx = cmd.substring(a + 1, b).toInt();
        unsigned long ms = (unsigned long)cmd.substring(b + 1).toInt();
        if (idx >= 0 && idx < NUM_MODES) { mode_types[idx] = MODE_TIMER; mode_timer_until[idx] = millis() + ms; }
      }
    }
    else if (cmd.startsWith("MODE_SENSOR_CFG_")) {
      // MODE_SENSOR_CFG_<idx>_<sensor>_<min>_<max>
      String tail = cmd.substring(String("MODE_SENSOR_CFG_").length());
      int a = tail.indexOf('_');
      int b = tail.indexOf('_', a + 1);
      int c = tail.indexOf('_', b + 1);
      if (a > 0 && b > 0 && c > 0) {
        int idx = tail.substring(0, a).toInt();
        int sensor = tail.substring(a + 1, b).toInt();
        float minv = tail.substring(b + 1, c).toFloat();
        float maxv = tail.substring(c + 1).toFloat();
        if (idx >= 0 && idx < NUM_MODES) {
          mode_types[idx] = MODE_SENSOR;
          mode_sensor_select[idx] = sensor;
          mode_sensor_min[idx] = minv;
          mode_sensor_max[idx] = maxv;
        }
      }
    }
    else if (cmd.startsWith("LIGHT_SET_")) {
      // LIGHT_SET_<plank>_<UV>_<cldW>_<HW>_<R>_<FR>_<BtmB>_<BtmS>
      // Values are PWM targets (0..255).
      String tail = cmd.substring(String("LIGHT_SET_").length());
      // parse 8 integers: plank + 7 channel values
      int vals[8];
      int k = 0;
      int last = 0;
      while (k < 8) {
        int next = tail.indexOf('_', last);
        if (next < 0) {
          vals[k] = tail.substring(last).toInt();
          break;
        }
        vals[k] = tail.substring(last, next).toInt();
        k++;
        last = next + 1;
      }

      if (k >= 6) {
        int plank = vals[0];
        if (plank >= 0 && plank < LIGHT_PLANKS_COUNT) {
          for (int i = 0; i < LIGHT_CHANNELS_COUNT; i++) {
            int v = vals[i + 1];
            if (v < 0) v = 0;
            if (v > 255) v = 255;
            light_pwm[plank][i] = v;
          }
          // TODO: map light_pwm[plank][*] to PWM pins / external dimmer driver.
        }
      }
    }
  }
}

