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
int in3 = 36; // for the pump
int in4 = 42; // for the pump
int trigger_trialDuration = 7;
int lickpin = 32;

int incomingByte = 0;   // for incoming serial data
float lick = 1;
char size_of_lick;
unsigned long myTime;
unsigned long trigger_duration = 10000;
unsigned long pumpTime;

char pre_lick = 0;
char pump_on = 0;
float lick_sig = -5;

int ii;

struct MyData
{
  uint32_t timestamp;
  float motion;
  float lick;
};

MyData data;
//void(* resetFunc) (void) = 0;

void setup() { 
  // ==== Motor setup ====
  // Set all the motor control pins to outputs
  //pinMode(enA, OUTPUT);
  pinMode(in3, OUTPUT);
  pinMode(in4, OUTPUT);
  pinMode(lickpin, INPUT);
  pinMode(trigger_trialDuration, OUTPUT);
  
  // Turn off motors - Initial state
  digitalWrite(in3, LOW);
  digitalWrite(in4, LOW);
  digitalWrite(trigger_trialDuration, LOW);

  Serial.begin(115200);     // 9600 opens serial port, sets data rate to 9600 bps
  size_of_lick = sizeof(lick);
  sensor.setup();
  size_of_y = sizeof(y);
  
  data.timestamp = millis() - myTime;
  data.motion = 2;
  data.lick = 2;
  size_of_data = sizeof(data);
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
//      else if (incomingByte == 126){
//        resetFunc();
//      }
      else if (incomingByte == 127){
        Serial.begin(115200);
      }
    }
    readMotionData();
  }
  
}


void pumpControl(){
  pumpTime = millis();
  digitalWrite(trigger_trialDuration,HIGH);
  digitalWrite(in3, HIGH);
  for (int i = 0; i < incomingByte*200; i++) {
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

//  ii = (ii + 1) % 1000;
//  if (ii == 0){
//    Serial.write((byte*) &lick, size_of_lick);
//  }
}


void readMotionData(){
  //int8_t dx, dy;
  sensor.displacement( &dx, &dy );
  // Integrate displacements
  // x += dx;
  data.motion = data.motion + dy;
  readLickData();
  data.timestamp = millis() - myTime;

  ii = (ii + 1) % 200;
  if (ii == 0){
//    Serial.write((byte*) &y, size_of_y);
    Serial.write((byte*) &data, size_of_data);
    data.motion = 2;
  }
}
