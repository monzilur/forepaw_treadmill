#include <ADNS3080.h>
#include <Arduino.h>

// SPI pins:
#define PIN_RESET     9       
#define PIN_CS        10

ADNS3080 <PIN_RESET, PIN_CS> sensor;

// Initial position
int x = 0;
float y = 2;
int8_t dx, dy;
char size_of_y;
char size_of_data;

// Motor A connections
int in1 = 5; // for the pump
int in2 = 6; // for the pump
int in3 = 36; // for the pump
int in4 = 42; // for the pump
int trigger_trialDuration = 9;
int lickpin = 32;

int incomingByte = 0;   // for incoming serial data
int pump_iteration_num;

unsigned long myTime;
unsigned long trigger_duration = 6500;
unsigned long pumpTime;

char pre_lick = 0;
float lick_sig = -5;
int motion_history = 0;

int ii;

struct MyData
{
  uint32_t timestamp;
  int16_t motion;
  uint16_t lick;
};

uint8_t calculateChecksum(const uint8_t* data, size_t len) {
    uint8_t checksum = 0;
    for (size_t i = 0; i < len; ++i) {
        checksum += data[i];
    }
    return checksum;
}

MyData data;
//void(* resetFunc) (void) = 0;

void setup() { 
  // ==== Motor setup ====
  // Set all the motor control pins to outputs
  //pinMode(enA, OUTPUT);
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

  Serial.begin(115200);     // 9600 opens serial port, sets data rate to 9600 bps
  sensor.setup();
  size_of_y = sizeof(y);

  myTime = millis();
  data.timestamp = millis() - myTime;
  data.motion = 0;
  data.lick = 0;
  size_of_data = sizeof(data);

  #if defined(ARDUINO_AVR_UNO)
  pump_iteration_num = 4;
  #elif defined(ARDUINO_SAM_DUE)
  pump_iteration_num = 40;
  // Add more elif blocks for other board types as needed
  #else
  pump_iteration_num = 4;
  #endif
}


void loop() {
  readMotionData();
  // send data only when you receive data:
  if (Serial.available()) {
    // read the incoming byte:
    incomingByte = Serial.read();
    // depending on the usb input take one of the follwoing actions
    if (incomingByte > 0){
      //Serial.print(incomingByte);
      if (incomingByte < 60){
        pumpControl();
      }
      else if (incomingByte == 127){
        Serial.begin(115200);
        myTime = millis();
      }
    }
    readMotionData();
  }
  
}


void pumpControl(){
  pumpTime = millis();
  digitalWrite(trigger_trialDuration,HIGH);
  digitalWrite(in3, HIGH);
  for (int i = 0; i < incomingByte*pump_iteration_num; i++) { //may be the factor is different for due
    // and uno - 200
    readMotionData();
  }
  digitalWrite(in3, LOW);
  while (millis() - pumpTime < trigger_duration) {
    readMotionData();
  }
  digitalWrite(trigger_trialDuration,LOW);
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


void readMotionData(){
  //int8_t dx, dy;
  sensor.displacement( &dx, &dy );
  // Integrate displacements
  // x += dx;
  data.motion = data.motion + dy;
  readLickData();

//  test
//  data.motion = -5432;
//  data.lick = 9870;

  ii = (ii + 1) % 100;
  if (ii == 0){
    data.timestamp = millis() - myTime;
    uint8_t checksum = calculateChecksum((uint8_t*)&data, size_of_data);
//    Serial.write((byte*) &y, size_of_y);
    Serial.write('<'); // Start marker
    Serial.write((const uint8_t *)&data, sizeof(data));
    Serial.write(checksum);
    Serial.write('>'); // End marker
//    Serial.write((byte*) &data, size_of_data);
    data.motion = 0;
  }
}


void motorON(int pin1, int pin2) {
  myTime = millis();
  // Send signal through usb
  Serial.print("SS");
  digitalWrite(pin2, LOW);
  // Start trigger
  digitalWrite(trigger_trialDuration,HIGH);
  Serial.print("TS");
  // Set motors to speed
  // For PWM maximum possible values are 0 to 255
  // Initialize time and displacement counter
  analogWrite(pin1, top_speed);
}

void motorOFF(int pin1, int pin2) {
  Serial.print("EN");
  // Turn off motors
  digitalWrite(pin1, LOW);
  digitalWrite(pin2, LOW);
  digitalWrite(trigger_trialDuration,LOW);
}
