#include <ADNS3080.h>
#include <Arduino.h>

// ===== Configuration =====
// SPI pins for optical sensor
#define PIN_RESET     9       
#define PIN_CS        10

// Motor pins
const int in1 = 5;
const int in2 = 6;
const int in3 = 36;  // Pump control
const int in4 = 42;  // Pump control (unused in most scripts)
const int trigger_trialDuration = 11;
const int lickpin = 32;

// Parameters
const int top_speed = 191;
const int reward_duration = 18;
const unsigned long motor_duration = 35000;
const unsigned long trigger_duration = 6500;
const unsigned long reward_delay = 1000;

// Variables
int incomingByte = 0;
int pump_iteration_num;
float lick = 2;
float lick_history = 1;
char size_of_lick;

unsigned long myTime;
unsigned long motorTime;
unsigned long pumpTime;

char pre_lick = 0;
char pump_ran = 0;
uint8_t motor_on = 1;
float lick_sig = -5;

int ii;

// Optical sensor variables
ADNS3080 <PIN_RESET, PIN_CS> sensor;
int x = 0;
float y = 2;
int8_t dx, dy;
char size_of_y;
char size_of_data;

// Data structure for optical sensor
struct MyData {
  uint32_t timestamp;
  int16_t motion;
  uint16_t lick;
  uint8_t motor;  // 0 = off, 1 = on
};
MyData data;

// ===== Function Prototypes =====
void motorON();
void motorOFF();
void readLickData();
void pumpControl();
void pumpTest();
void readMotionData();
uint8_t calculateChecksum(const uint8_t* data, size_t len);

// ===== Setup =====
void setup() { 
  // Motor setup
  pinMode(in1, OUTPUT);
  pinMode(in2, OUTPUT);
  pinMode(in3, OUTPUT);
  pinMode(in4, OUTPUT);
  pinMode(lickpin, INPUT);
  pinMode(trigger_trialDuration, OUTPUT);
  
  // Turn off motors - Initial state
  digitalWrite(in1, LOW);
  digitalWrite(in2, LOW);
  digitalWrite(in3, LOW);
  digitalWrite(in4, LOW);
  digitalWrite(trigger_trialDuration, LOW);

  // Serial communication
  Serial.begin(115200);
  
  // Initialize variables
  size_of_lick = sizeof(lick);
  motorTime = millis();
  myTime = millis();
  
  // Optical sensor setup
  sensor.setup();
  size_of_y = sizeof(y);
  data.timestamp = millis() - myTime;
  data.motion = 0;
  data.lick = 0;
  size_of_data = sizeof(data);

  // Determine pump iteration number based on board type
  #if defined(ARDUINO_AVR_UNO)
    pump_iteration_num = 200;
  #elif defined(ARDUINO_SAM_DUE)
    pump_iteration_num = 1000;
  #else
    pump_iteration_num = 200;
  #endif
}

// ===== Main Loop =====
void loop() {
  // Read motion data continuously
  readMotionData();
  
  // Process serial commands
  if (Serial.available()) {
    incomingByte = Serial.read();
    
    if (incomingByte > 0) {
      if (incomingByte < 30) {
        pumpControl();
      }
      else if (incomingByte == 124) {
        motorON();
      }
      else if (incomingByte == 121) {
        pumpTest();
      }
      else if (incomingByte == 124) {
        motorON();
      }
      else if (incomingByte == 126) {
        // Reset function (commented out as it's dangerous)
        // resetFunc();
      }
      else if (incomingByte == 127) {
        Serial.begin(115200);
        myTime = millis();
      }
    }
    readMotionData();
  }
  
  // Check if motor should be turned off
  if (motor_on == 1) {
    if (millis() - motorTime > motor_duration) {
      motorOFF();
    }
  }
}

// ===== Functions =====
void motorON() {
  digitalWrite(trigger_trialDuration, HIGH);
  analogWrite(in1, top_speed);
  motorTime = millis();
  motor_on = 1;
}

void motorOFF() {
  digitalWrite(in1, LOW);
  digitalWrite(trigger_trialDuration, LOW);
  motor_on = 0;
}

void readLickData(){
  if (digitalRead(lickpin)) {
    if (pre_lick == 0){
      data.lick += 1;
      pre_lick = 1;
    }
  }
  else {
      pre_lick = 0;
  }
}

void pumpControl() {
  pumpTime = millis();
  digitalWrite(trigger_trialDuration, HIGH);
  digitalWrite(in3, HIGH);
  
  for (int i = 0; i < incomingByte * pump_iteration_num; i++) {
    readMotionData();
  }
  
  digitalWrite(in3, LOW);
  
  while (millis() - pumpTime < trigger_duration) {
    readMotionData();
  }
  
  digitalWrite(trigger_trialDuration, LOW);
}

void pumpTest() {
  digitalWrite(in3, HIGH);
  for (int i = 0; i < reward_duration * pump_iteration_num; i++) {
    readLickData();
  }
  digitalWrite(in3, LOW);
}

void readMotionData() {
  sensor.displacement(&dx, &dy);
  data.motion = data.motion + dy;
  readLickData();
  data.motor = motor_on

  ii = (ii + 1) % 100;
  if (ii == 0) {
    data.timestamp = millis() - myTime;
    uint8_t checksum = calculateChecksum((uint8_t*)&data, size_of_data);
    Serial.write('<');
    Serial.write((const uint8_t *)&data, sizeof(data));
    Serial.write(checksum);
    Serial.write('>');
    data.motion = 0;
  }
}

uint8_t calculateChecksum(const uint8_t* data, size_t len) {
  uint8_t checksum = 0;
  for (size_t i = 0; i < len; ++i) {
    checksum += data[i];
  }
  return checksum;
}