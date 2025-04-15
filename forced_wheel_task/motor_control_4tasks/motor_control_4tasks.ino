// Motor A connections
int in1 = 6;
int in2 = 7;
int trigger_trialDuration = 9;

int incomingByte = 0;   // for incoming serial data
int top_speed = 0; // this has to be from 0 to 255
int numOfSteps = 10;
int accelarationStepSize = top_speed/numOfSteps;

int trigger_fineStr = 11;

int delayPeriod = 1000;
int iterationNum =84;//270;
unsigned long myTime = millis();

void setup() { 
  // ==== Motor setup ====
  // Set all the motor control pins to outputs
  //pinMode(enA, OUTPUT);
  pinMode(in1, OUTPUT);
  pinMode(in2, OUTPUT);

  pinMode(trigger_trialDuration, OUTPUT);
  pinMode(trigger_fineStr, OUTPUT);
  
  // Turn off motors - Initial state
  digitalWrite(in1, LOW);
  digitalWrite(in2, LOW);
  digitalWrite(trigger_trialDuration, LOW);
  digitalWrite(trigger_fineStr, LOW);

  Serial.begin(115200);     // 9600 opens serial port, sets data rate to 9600 bps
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
      Serial.print(incomingByte);

    // Forward task
    if (incomingByte == 49){
      // function for motor direction and speed
      top_speed = 191; //255*7.5/10: our motors top speed is 10 RPM; the desired speed
      // for forward direction is 8 cm/s which amounts to 7.5 RPM
      digitalWrite(trigger_trialDuration,LOW);
      speedControl(in1,in2);
    }
    
    // Backward task
    else if (incomingByte == 50){
      top_speed = 96; // 255*3.75/10: our motors top speed is 10 RPM; the desired speed
      // for backward direction is 4 cm/s which amounts to 3.75 RPM
      digitalWrite(trigger_trialDuration,LOW);
      speedControl(in2,in1);
    }

    // Speed up task
    else if (incomingByte == 51){
      top_speed = 255; // 255*3.75/10: our motors top speed is 10 RPM; the desired speed
      // for backward direction is 4 cm/s which amounts to 3.75 RPM
      digitalWrite(trigger_trialDuration,LOW);
      speedControl(in1,in2);
    }

    // Speed down task
    else if (incomingByte == 52){
      top_speed = 127; // 255*3.75/10: our motors top speed is 10 RPM; the desired speed
      // for backward direction is 4 cm/s which amounts to 3.75 RPM
      digitalWrite(trigger_trialDuration,LOW);
      speedControl(in1,in2);
    }
  
    else {
      digitalWrite(trigger_trialDuration, LOW);
      digitalWrite(trigger_fineStr, LOW);
    }
  }

  else {
    digitalWrite(in1, LOW);
    digitalWrite(in2, LOW);
    digitalWrite(trigger_trialDuration, LOW);
    digitalWrite(trigger_fineStr, LOW);
  }
  
  //delay(25); // sets how frequently arduino reads from usb
}
// Reading output off the USB
// byte code:
// SS = start, EN = end, TS = top speed
// Any integer elaspsed time in second
// This function lets you control spinning direction of motors
void speedControl(int pin1, int pin2) {
  myTime = millis();
  int speed = 0;
  // Send signal through usb
  Serial.print("SS");
  digitalWrite(pin2, LOW);
  // Start trigger
  digitalWrite(trigger_fineStr, LOW);
  digitalWrite(trigger_trialDuration,HIGH);
  // Accelerate from zero to maximum speed in 3s
  for (int i = 0; i < numOfSteps; i++) {
    speed = i*accelarationStepSize;
    analogWrite(pin1, speed);
    delay(300);
  }
  Serial.print("TS");
  // Set motors to speed
  // For PWM maximum possible values are 0 to 255
  // Initialize time and displacement counter
  analogWrite(pin1, top_speed);
  analogWrite(trigger_fineStr, top_speed);
  for (int i = 0; i < iterationNum; i++) {
    Serial.print((int)(millis() - myTime)/1000, DEC);
    delay(delayPeriod);
  }
  digitalWrite(trigger_fineStr, LOW);
  Serial.print((int)(millis() - myTime)/1000, DEC);
  // Decelerate from maximum speed to zero
  for (int i = numOfSteps; i > 0; --i) {
    speed = i*accelarationStepSize;
    analogWrite(pin1, speed);
    delay(300);
  }
 
  Serial.print((int)(millis() - myTime)/1000, DEC);
  Serial.print("EN");
  // Turn off motors
  digitalWrite(pin1, LOW);
  digitalWrite(pin2, LOW);
  digitalWrite(trigger_trialDuration,HIGH);
}
