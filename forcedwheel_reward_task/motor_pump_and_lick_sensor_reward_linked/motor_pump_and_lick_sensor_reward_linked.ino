// Motor A connections
int in1 = 6;
int in2 = 5; // always low for forward direction
int in3 = 36; // for the pump
int in4 = 42; // for the pump
int trigger_trialDuration = 7;
int lickpin = 32;

int reward_duration = 18;
int top_speed = 191;
int incomingByte = 0;   // for incoming serial data
int pump_iteration_num;
float lick = 2;
float lick_history = 1;
char size_of_lick;
unsigned long myTime;
unsigned long motorTime;
unsigned long motor_duration = 35000;
unsigned long reward_delay = 1000;

char pre_lick = 0;
char pump_ran = 0;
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

  #if defined(ARDUINO_AVR_UNO)
  pump_iteration_num = 200;
  #elif defined(ARDUINO_SAM_DUE)
  pump_iteration_num = 1000;
  // Add more elif blocks for other board types as needed
  #else
  pump_iteration_num = 200;
  #endif
}


void loop() {
  // send data only when you receive data:
  if (Serial.available()) {
    // read the incoming byte:
    incomingByte = Serial.read();
    // depending on the usb input take one of the follwoing actions
    if (incomingByte > 0){
      //Serial.print(incomingByte);
      if (incomingByte == 124){
        motorON();
      }
      else if (incomingByte == 121){
        pumpTest();
      }
//      else if (incomingByte == 126){
//        resetFunc();
//      }
      else if (incomingByte == 127){
        Serial.begin(115200);
      }
    }
  }
  readLickData();
  
  if (motor_on == 1){
    if (millis() - motorTime > motor_duration){
      motorOFF();
    }
  }
}

void motorON(){
  digitalWrite(trigger_trialDuration,HIGH);
  analogWrite(in1, top_speed);
  Serial.write('<'); // Start marker
  Serial.write((byte*)&lick_sig, size_of_lick);
  Serial.write('>'); // End marker
  Serial.write('<'); // Start marker
  Serial.write((byte*)&lick_sig, size_of_lick);
  Serial.write('>'); // End marker
  motorTime = millis();
  motor_on = 1;

  while (millis() - motorTime <= reward_delay){
    readLickData();
  }
   pumpControl();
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

  ii = (ii + 1) % pump_iteration_num;
  if (ii == 0){
//    if (lick - lick_history > 50 || lick - lick_history <= 0){
//      lick = lick_history + 1;
//    }
//    else {
//      lick_history = lick - 1;
//    }
    Serial.write('<'); // Start marker
    Serial.write((byte*) &lick, size_of_lick);
    Serial.write('>'); // End marker
  }
}

void pumpControl(){
  myTime = millis();
  digitalWrite(in3, HIGH);
  for (int i = 0; i < reward_duration*pump_iteration_num; i++) {
    readLickData();
  }
  digitalWrite(in3, LOW);
  while ((millis() - myTime) < 10000) {
    readLickData();
  }
}

void pumpTest(){
  digitalWrite(in3, HIGH);
  for (int i = 0; i < reward_duration*pump_iteration_num; i++) {
    readLickData();
  }
  digitalWrite(in3, LOW);
}
