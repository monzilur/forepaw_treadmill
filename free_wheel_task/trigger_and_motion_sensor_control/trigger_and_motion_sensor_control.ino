#include <ADNS3080.h>

// SPI pins:
#define PIN_RESET     9       
#define PIN_CS        10

ADNS3080 <PIN_RESET, PIN_CS> sensor;

// Initial position
int x = 0;
float y = 2;
int8_t dx, dy;
char size_of_y;

// Motor A connections
int in1 = 48;
int in2 = 50; // always low for forward direction
int in3 = 36; // for the pump
int in4 = 42; // for the pump
int trigger_trialDuration = 7;
int lickpin = 32;

int top_speed = 191;
int incomingByte = 0;   // for incoming serial data
float lick = 1;
char size_of_lick;
unsigned long myTime;
unsigned long motorTime;
unsigned long motor_duration = 35000;

char pre_lick = 0;
char pump_on = 0;
char motor_on = 0;
float lick_sig = -5;

int ii;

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
  size_of_lick = sizeof(lick);
  motorTime = millis();
  sensor.setup();
  size_of_y = sizeof(y);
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
      else if (incomingByte == 124){
        motorON();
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
  
  if (motor_on == 1){
    if (millis() - motorTime > motor_duration){
      motorOFF();
    }
  }
}

void motorON(){
  digitalWrite(trigger_trialDuration,HIGH);
  analogWrite(in1, top_speed);
  Serial.write((byte*)&lick_sig, size_of_lick);
  motorTime = millis();
  motor_on = 1;
}

void motorOFF(){
  digitalWrite(in1, LOW);
  digitalWrite(trigger_trialDuration,LOW);
  motor_on = 0;
}

void readLickData(){
  if (digitalRead(lickpin)) {
    if (pre_lick == 0){
      lick += 1;
      pre_lick = 1;
    }
  }
  else {
      pre_lick = 0;
  }

  ii = (ii + 1) % 1000;
  if (ii == 0){
    Serial.write((byte*) &lick, size_of_lick);
  }
}

void pumpControl(){
  myTime = millis();
  digitalWrite(in3, HIGH);
  for (int i = 0; i < incomingByte*200; i++) {
    readMotionData();
  }
  digitalWrite(in3, LOW);
  while ((millis() - myTime)/1000 < 10) {
    readMotionData();
  }
}

void readMotionData(){
  //int8_t dx, dy;
  sensor.displacement( &dx, &dy );
  // Integrate displacements
  // x += dx;
  y = y + dy;

  ii = (ii + 1) % 1000;
  if (ii == 0){
    Serial.write((byte*) &y, size_of_y);
    y = 2;
  }
}
