// Motor A connections
int trigger_trialDuration = 7;

int incomingByte = 0;   // for incoming serial data255
int numOfSteps = 10;

int delayPeriod = 1000;
int iterationNum =84;//270;
unsigned long myTime = millis();

void setup() { 
  pinMode(trigger_trialDuration, OUTPUT);
  digitalWrite(trigger_trialDuration, LOW);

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

    if (incomingByte == 124){
      // for forward direction is 8 cm/s which amounts to 7.5 RPM
      digitalWrite(trigger_trialDuration,LOW);
      speedControl();
    }
  
    else {
      digitalWrite(trigger_trialDuration, LOW);
    }
  }

  else {
    digitalWrite(trigger_trialDuration, LOW);
  }
  
  //delay(25); // sets how frequently arduino reads from usb
}
// Reading output off the USB
// byte code:
// SS = start, EN = end, TS = top speed
// Any integer elaspsed time in second
// This function lets you control spinning direction of motors
void speedControl() {
  myTime = millis();
  int speed = 0;
  // Send signal through usb
  Serial.print("SS");
  // Start trigger
  digitalWrite(trigger_trialDuration,HIGH);
  delay(300 * numOfSteps);
  Serial.print("TS");
  
  for (int i = 0; i < iterationNum; i++) {
    Serial.print(((int)(millis() - myTime)/1000), DEC);
    delay(delayPeriod);
  }
  Serial.print(((int)(millis() - myTime)/1000), DEC);
  
  delay(300 * numOfSteps);
 
  Serial.print(((int)(millis() - myTime)/1000), DEC);
  Serial.print("EN");
  digitalWrite(trigger_trialDuration,HIGH);
}
