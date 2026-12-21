/*
 * CROP STEERING FIRMWARE - Arduino Integration
 * ═════════════════════════════════════════════════════════════════
 * 
 * This sketch shows how to extend IntegratedController.ino to support
 * Crop Steering physiological control signals.
 * 
 * Key additions:
 * 1. Growth phase mode pins (digital outputs for LEDs/relays)
 * 2. Hormonal signal PWM outputs (for stress indicators, etc)
 * 3. Telemetry expansion for new metrics
 * 
 * Hardware requirements:
 * - Arduino with multiple analog/digital I/O
 * - DHT22/DHT11 for temperature/humidity
 * - Analog sensors: EC, pH, float trigger, gas sensor
 * - PWM pins for light spectrum control
 * - Mode selector pins (6x digital outputs for phase indicators)
 * 
 * Protocol: Serial @ 115200 baud
 */

#include <DHT.h>
#include <Wire.h>

// ═══════════════════════════════════════════════════════════════
// PIN DEFINITIONS
// ═══════════════════════════════════════════════════════════════

// Climate sensors
#define DHT1_PIN 2
#define DHT2_PIN 3
#define DHT_TYPE DHT22

// Analog sensors (A0-A7)
#define PH_RAW_PIN A0
#define TDS_RAW_PIN A1
#define FLOAT_TRIG_PIN A2
#define GAS_SENSOR_PIN A3

// Light control PWM (0-255)
#define LIGHT_BLUE_PIN 5      // PWM top blue
#define LIGHT_RED_PIN 6       // PWM top red
#define LIGHT_FR_PIN 9        // PWM far-red
#define LIGHT_BTM_B_PIN 10    // PWM bottom blue
#define LIGHT_BTM_S_PIN 11    // PWM bottom spectrum (mixed)

// Growth phase indicator pins (digital output)
#define MODE_PIN_0 8          // INIT
#define MODE_PIN_1 12         // VEGETATIVE
#define MODE_PIN_2 13         // TRANSITION (LED warning)
#define MODE_PIN_3 A4         // GENERATIVE (digital)
#define MODE_PIN_4 A5         // BULKING (digital)
#define MODE_PIN_5 7          // RIPENING (digital)

const int MODE_PINS[] = {MODE_PIN_0, MODE_PIN_1, MODE_PIN_2, MODE_PIN_3, MODE_PIN_4, MODE_PIN_5};
const int NUM_MODE_PINS = 6;

// Pump/valve control
#define PUMP_PIN 4            // PWM pump speed

// Thyristor control (heater/AC)
#define THYRISTOR_PIN 14      // PWM or relay

// ═══════════════════════════════════════════════════════════════
// GLOBAL VARIABLES
// ═══════════════════════════════════════════════════════════════

DHT dht1(DHT1_PIN, DHT_TYPE);
DHT dht2(DHT2_PIN, DHT_TYPE);

// Telemetry
float t1, h1, vpd1;
float t2, h2, vpd2;
float w_avg;
int ph_raw_adc, tds_raw_adc, gas_adc;
float ph_voltage, ph_comp;
float tds_voltage, ec_uS_cm, tds_ppm;
float gas_voltage;
boolean float_trig;
boolean pump_running;
int pump_speed;
boolean thyristor_on;
boolean toggle_state;
int active_mode_idx = 0;

// Calibration constants
const float PH_SLOPE = -0.0592;  // mV/pH
const float PH_INTERCEPT = 3.0;  // V at pH 7
const float TDS_SLOPE = 2.0;     // ppm/V (adjust for your sensor)
const int VCC = 5000;             // 5V in mV

// Command buffer
char cmd_buffer[128];
int cmd_idx = 0;

// ═══════════════════════════════════════════════════════════════
// SETUP & LOOP
// ═══════════════════════════════════════════════════════════════

void setup() {
  Serial.begin(115200);
  
  // Initialize sensors
  dht1.begin();
  dht2.begin();
  
  // Initialize pins
  for (int i = 0; i < NUM_MODE_PINS; i++) {
    pinMode(MODE_PINS[i], OUTPUT);
    digitalWrite(MODE_PINS[i], LOW);
  }
  
  pinMode(PUMP_PIN, OUTPUT);
  analogWrite(PUMP_PIN, 0);
  
  pinMode(THYRISTOR_PIN, OUTPUT);
  digitalWrite(THYRISTOR_PIN, LOW);
  
  // Light control pins
  pinMode(LIGHT_BLUE_PIN, OUTPUT);
  pinMode(LIGHT_RED_PIN, OUTPUT);
  pinMode(LIGHT_FR_PIN, OUTPUT);
  pinMode(LIGHT_BTM_B_PIN, OUTPUT);
  pinMode(LIGHT_BTM_S_PIN, OUTPUT);
  
  // Set default spectrum (white balanced)
  analogWrite(LIGHT_BLUE_PIN, 128);
  analogWrite(LIGHT_RED_PIN, 128);
  analogWrite(LIGHT_FR_PIN, 32);
  
  delay(1000);
  Serial.println("READY");
}

void loop() {
  // Read sensors
  read_sensors();
  
  // Transmit telemetry (CSV format, 24 fields)
  transmit_telemetry();
  
  // Handle incoming commands
  if (Serial.available()) {
    handle_command();
  }
  
  delay(500);  // Update every 500ms
}

// ═══════════════════════════════════════════════════════════════
// SENSOR READING
// ═══════════════════════════════════════════════════════════════

void read_sensors() {
  // Temperature & Humidity
  t1 = dht1.readTemperature();
  h1 = dht1.readHumidity();
  vpd1 = calculate_vpd(t1, h1);
  
  t2 = dht2.readTemperature();
  h2 = dht2.readHumidity();
  vpd2 = calculate_vpd(t2, h2);
  
  w_avg = (t1 + t2) / 2.0;
  
  // Analog sensors (raw ADC)
  ph_raw_adc = analogRead(PH_RAW_PIN);
  tds_raw_adc = analogRead(TDS_RAW_PIN);
  gas_adc = analogRead(GAS_SENSOR_PIN);
  
  // Convert to voltage
  ph_voltage = (ph_raw_adc / 1023.0) * VCC / 1000.0;  // V
  tds_voltage = (tds_raw_adc / 1023.0) * VCC / 1000.0;  // V
  gas_voltage = (gas_adc / 1023.0) * VCC / 1000.0;  // V
  
  // pH calculation (simplified)
  // Real implementation: use calibration points
  ph_comp = 7.0 - ((ph_voltage - 1.5) / PH_SLOPE);
  ph_comp = constrain(ph_comp, 0, 14);
  
  // EC/TDS calculation
  ec_uS_cm = (tds_voltage / VCC * 1000.0);  // µS/cm
  tds_ppm = ec_uS_cm * TDS_SLOPE;
  
  // Float trigger
  float_trig = analogRead(FLOAT_TRIG_PIN) > 512;
}

float calculate_vpd(float temp, float humidity) {
  // Simplified VPD calculation
  // VPD = (SVP_sat - SVP_actual) in kPa
  
  if (isnan(temp) || isnan(humidity)) return 0;
  
  // Magnus formula for saturated vapor pressure
  float svp_sat = 0.6108 * exp((17.27 * temp) / (temp + 237.7));  // kPa
  float svp_actual = (humidity / 100.0) * svp_sat;
  float vpd = svp_sat - svp_actual;
  
  return vpd;
}

// ═══════════════════════════════════════════════════════════════
// TELEMETRY TRANSMISSION
// ═══════════════════════════════════════════════════════════════

void transmit_telemetry() {
  // CSV format: 24 fields
  // t1,h1,vpd1,w1,t2,h2,vpd2,w2,w_avg, ph_raw_adc,ph_voltage,ph_comp,
  // tds_raw_adc,tds_voltage,ec_uS_cm,tds_ppm, gas_adc,gas_voltage,
  // float_trig,pump_running,pump_speed,thyristor,toggle_state,active_mode_idx
  
  Serial.print(t1, 2); Serial.print(",");
  Serial.print(h1, 2); Serial.print(",");
  Serial.print(vpd1, 3); Serial.print(",");
  Serial.print(w_avg, 2); Serial.print(",");
  Serial.print(t2, 2); Serial.print(",");
  Serial.print(h2, 2); Serial.print(",");
  Serial.print(vpd2, 3); Serial.print(",");
  Serial.print(w_avg, 2); Serial.print(",");
  Serial.print(w_avg, 2); Serial.print(",");
  
  Serial.print(ph_raw_adc); Serial.print(",");
  Serial.print(ph_voltage, 3); Serial.print(",");
  Serial.print(ph_comp, 2); Serial.print(",");
  
  Serial.print(tds_raw_adc); Serial.print(",");
  Serial.print(tds_voltage, 3); Serial.print(",");
  Serial.print(ec_uS_cm, 2); Serial.print(",");
  Serial.print(tds_ppm, 1); Serial.print(",");
  
  Serial.print(gas_adc); Serial.print(",");
  Serial.print(gas_voltage, 3); Serial.print(",");
  
  Serial.print(float_trig ? 1 : 0); Serial.print(",");
  Serial.print(pump_running ? 1 : 0); Serial.print(",");
  Serial.print(pump_speed); Serial.print(",");
  Serial.print(thyristor_on ? 1 : 0); Serial.print(",");
  Serial.print(toggle_state ? 1 : 0); Serial.print(",");
  Serial.println(active_mode_idx);
}

// ═══════════════════════════════════════════════════════════════
// COMMAND HANDLER
// ═══════════════════════════════════════════════════════════════

void handle_command() {
  char c = Serial.read();
  
  if (c == '\n' || c == '\r') {
    if (cmd_idx > 0) {
      cmd_buffer[cmd_idx] = '\0';
      parse_command(cmd_buffer);
      cmd_idx = 0;
    }
    return;
  }
  
  if (cmd_idx < sizeof(cmd_buffer) - 1) {
    cmd_buffer[cmd_idx++] = c;
  }
}

void parse_command(char* cmd) {
  // TOGGLE_ON / TOGGLE_OFF
  if (strncmp(cmd, "TOGGLE_ON", 9) == 0) {
    toggle_state = true;
    // Implement your toggle logic here
    return;
  }
  if (strncmp(cmd, "TOGGLE_OFF", 10) == 0) {
    toggle_state = false;
    return;
  }
  
  // PIN<pin>_ON / PIN<pin>_OFF (mode pins)
  if (strncmp(cmd, "PIN", 3) == 0) {
    int pin_num = atoi(cmd + 3);
    if (strstr(cmd, "_ON")) {
      // Set mode pin ON
      for (int i = 0; i < NUM_MODE_PINS; i++) {
        if (MODE_PINS[i] == pin_num) {
          digitalWrite(pin_num, HIGH);
          active_mode_idx = i;
          return;
        }
      }
    } else if (strstr(cmd, "_OFF")) {
      digitalWrite(pin_num, LOW);
      return;
    }
  }
  
  // PUMP_START / PUMP_STOP / PUMP_SPEED_<0..255>
  if (strncmp(cmd, "PUMP_START", 10) == 0) {
    pump_running = true;
    pump_speed = 200;
    analogWrite(PUMP_PIN, pump_speed);
    return;
  }
  if (strncmp(cmd, "PUMP_STOP", 9) == 0) {
    pump_running = false;
    pump_speed = 0;
    analogWrite(PUMP_PIN, 0);
    return;
  }
  if (strncmp(cmd, "PUMP_SPEED_", 11) == 0) {
    int speed = atoi(cmd + 11);
    pump_speed = constrain(speed, 0, 255);
    pump_running = (pump_speed > 0);
    analogWrite(PUMP_PIN, pump_speed);
    return;
  }
  
  // THYRISTOR_ON / THYRISTOR_OFF
  if (strncmp(cmd, "THYRISTOR_ON", 12) == 0) {
    thyristor_on = true;
    digitalWrite(THYRISTOR_PIN, HIGH);
    return;
  }
  if (strncmp(cmd, "THYRISTOR_OFF", 13) == 0) {
    thyristor_on = false;
    digitalWrite(THYRISTOR_PIN, LOW);
    return;
  }
  
  // LIGHT_<channel>_<0..255> (PWM spectrum control)
  if (strncmp(cmd, "LIGHT_BLUE_", 11) == 0) {
    int val = atoi(cmd + 11);
    analogWrite(LIGHT_BLUE_PIN, constrain(val, 0, 255));
    return;
  }
  if (strncmp(cmd, "LIGHT_RED_", 10) == 0) {
    int val = atoi(cmd + 10);
    analogWrite(LIGHT_RED_PIN, constrain(val, 0, 255));
    return;
  }
  if (strncmp(cmd, "LIGHT_FR_", 9) == 0) {
    int val = atoi(cmd + 9);
    analogWrite(LIGHT_FR_PIN, constrain(val, 0, 255));
    return;
  }
  
  // MODE_<0..6>_ON (set phase mode pin)
  if (strncmp(cmd, "MODE_", 5) == 0) {
    int mode_idx = atoi(cmd + 5);
    if (mode_idx >= 0 && mode_idx < NUM_MODE_PINS) {
      if (strstr(cmd, "_ON")) {
        // Disable all others, enable this one
        for (int i = 0; i < NUM_MODE_PINS; i++) {
          digitalWrite(MODE_PINS[i], (i == mode_idx) ? HIGH : LOW);
        }
        active_mode_idx = mode_idx;
      }
    }
    return;
  }
}

/*
 * EXAMPLE CONTROL SEQUENCES FROM PYTHON
 * ═══════════════════════════════════════════════════════════════
 * 
 * Start growth cycle (INIT phase):
 *   MODE_0_ON
 *   LIGHT_BLUE_100    (40% of 255)
 *   LIGHT_RED_100
 *   LIGHT_FR_20
 * 
 * Transition to VEGETATIVE:
 *   MODE_1_ON
 *   LIGHT_BLUE_128    (50%)
 *   LIGHT_RED_128
 *   LIGHT_FR_32
 *   PUMP_SPEED_150    (start irrigation)
 * 
 * Adjust nutrient dosing (from ControlSystem):
 *   PUMP_SPEED_180    (increases EC by 0.1 mS/cm over 10 min)
 * 
 * Emergency: High VPD during TRANSITION
 *   LIGHT_BLUE_75     (reduce intensity)
 *   PUMP_STOP         (reduce transpiration)
 *   THYRISTOR_OFF     (cooling off to increase RH)
 */
