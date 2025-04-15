// Motor A connections
int in1 = 5;
int in2 = 6;
int trigger_trialDuration = 12;
int lickpin = 2;

int incomingByte = 0;   // for incoming serial data
unsigned long lick = 1;
char size_of_lick;
unsigned long myTime;
char pre_lick = 0;

int ii;

void setup() { 
  // ==== Motor setup ====
  // Set all the motor control pins to outputs
  //pinMode(enA, OUTPUT);
  pinMode(in1, OUTPUT);
  pinMode(in2, OUTPUT);
  pinMode(lickpin, INPUT);
  pinMode(trigger_trialDuration, OUTPUT);
  
  // Turn off motors - Initial state
  digitalWrite(in1, LOW);
  digitalWrite(in2, LOW);
  digitalWrite(trigger_trialDuration, LOW);

  Serial.begin(115200);     // 9600 opens serial port, sets data rate to 9600 bps
  size_of_lick = sizeof(lick);
}

void loop() {
  // send data only when you receive data:
  if (Serial.available()) {
    // read the incoming byte:
    incomingByte = Serial.read();
    // depending on the usb input take one of the follwoing actions
    if (incomingByte > 0){
      //  Serial.print(incomingByte);
      if (incomingByte < 126){
        pumpControl();
      }
    }
  }
  readLickData();
}

void pumpControl(){
  myTime = millis();
  // run the pump
  digitalWrite(trigger_trialDuration,HIGH);
  // turn on pump
  digitalWrite(in1, HIGH);
  for (int i = 0; i < incomingByte*250; i++) {
    readLickData();
  }
  digitalWrite(in1, LOW);
  while ((millis() - myTime)/1000 < 10) {
    readLickData();
  }
  digitalWrite(trigger_trialDuration,LOW);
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

  ii = (ii + 1) % 400;
  if (ii == 0){
    Serial.write((byte*) &lick, size_of_lick);
  }
}
