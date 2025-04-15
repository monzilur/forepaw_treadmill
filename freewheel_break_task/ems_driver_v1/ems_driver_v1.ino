// Motor A connections
int enA = 5;
int in1 = 7;
int in2 = 8;
int trigger_trialDuration = 12;

int incomingByte = 0;   // for incoming serial data
int top_speed; // this has to be from 0 to 255
int duration = 10; // sec
float running_average = 271;
char sizeofvar;
int i = 0;

unsigned long myTime = millis();

void setup() { 
  // ==== Motor setup ====
  // Set all the motor control pins to outputs
  //pinMode(enA, OUTPUT);
  pinMode(enA, OUTPUT);
  pinMode(in1, OUTPUT);
  pinMode(in2, OUTPUT);
  pinMode(A2, INPUT);


  pinMode(trigger_trialDuration, OUTPUT);
  
  sizeofvar = sizeof(running_average);
  
  // Turn off motors - Initial state
  digitalWrite(enA, LOW);
  digitalWrite(in1, LOW);
  digitalWrite(in2, LOW);
  digitalWrite(trigger_trialDuration, LOW);

  Serial.begin(115200);
}

void loop() {
  // === Motor ===
  // send data only when you receive data:
  if (Serial.available()) {
    // read the incoming byte:
    incomingByte = Serial.read();

    // say what you got:
    Serial.print("IR");
    if (incomingByte > 0)
      top_speed = 4*incomingByte;
      Serial.print(top_speed);
      if (top_speed >= 250) {
        top_speed = 250;
      }
      running_average = 271;
      speedControl();
      
//    if (incomingByte == 49){
//      top_speed = 250; // PWM 50% duty cycle
//      speedControl();
//    }
//
//    if (incomingByte == 50){
//      top_speed = 192; // PWM 50% duty cycle
//      speedControl();
//    }
//    
//    else if (incomingByte == 51){
//      top_speed = 128; // PWM 100% duty cycle
//      speedControl();
//    }
//    
//    else if (incomingByte == 52){
//      top_speed = 64; // PWM 100% duty cycle
//      speedControl();
//    }
//    else if (incomingByte == 53){
//      top_speed = 0; // PWM 100% duty cycle
//      speedControl();
//    }        
  }
  readCurrent();
}


// This function lets you control spinning direction of motors
void speedControl() {
  myTime = millis();
  digitalWrite(trigger_trialDuration,HIGH);
  digitalWrite(in1, HIGH);
  analogWrite(enA, top_speed);
  while ((millis() - myTime)/1000 < duration) {
    readCurrent();
  }
  digitalWrite(enA, LOW);
  digitalWrite(trigger_trialDuration, LOW); 
  digitalWrite(in1, LOW);
}

void readCurrent(){
  int f = analogRead(A2);
  if (!(f < 350 && f > 265)) {
      f = 270;
  }
  running_average = running_average*0.999 + ((float) (0.001*f));
  i = (i + 1) % 1000; 
  if(i % 1000 == 0){
    Serial.write((byte*) &running_average, sizeofvar);
  }
}
