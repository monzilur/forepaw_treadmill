#include <ArduPID.h>

// Create the ArduPID controller object
ArduPID pid;

// Motor A connections
int enA = 5;
int in1 = 7;
int in2 = 8;
int trigger_trialDuration = 9;

int incomingByte = 0;   // for incoming serial data
int top_speed; // this has to be from 0 to 255
int duration = 5; // sec
double running_average = 1;
char sizeofvar;

double setpoint; // Desired speed
double kp = 1.0; // Proportional gain
double ki = 0.1; // Integral gain
double kd = 0.1; // Derivative gain

double speed_pwm = 0.0;
double output = 0.0;

unsigned long lastTime = 0;
unsigned long sampleTime = 10; // Sample time in milliseconds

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
  digitalWrite(in1, LOW);
  digitalWrite(in2, LOW);
  digitalWrite(trigger_trialDuration, LOW);

  Serial.begin(115200);

  // Set the PID sample time and tuning parameters
  pid.begin(&speed_pwm, &output, &setpoint, kp, ki, kd);
  pid.setBias(255.0 / 2.0);
  pid.SetOutputLimits(0, 255);
  pid.setWindUpLimits(-10, 10);
  pid.start();
}

void loop() {
  // === Motor ===
  // send data only when you receive data:
  if (Serial.available()) {
    // read the incoming byte:
    incomingByte = Serial.read();

    // say what you got:
    Serial.print("IR");
    if (incomingByte > 0) {
      Serial.print(incomingByte);
      pid.reset();
      top_speed = 2*incomingByte;
      if (top_speed >= 250) {
        top_speed = 250;
      }
      setpoint = top_speed;
      speedControl();
    }
  }
}

// This function controls the speed of the motor
void speedControl() {
  unsigned long currentTime = millis();
  digitalWrite(trigger_trialDuration,HIGH);
  digitalWrite(in1, HIGH);
  pid.SetMode(AUTOMATIC);
  // update the setpoint of the existing ArduPID object
  pid.Setpoint(top_speed);
  analogWrite(enA, top_speed);
  while ((millis() - currentTime)/1000 < duration) {
    readCurrent();
  }
  digitalWrite(trigger_trialDuration, LOW); 
  digitalWrite(in1, LOW);
}

// This function reads the current from the sensor and computes the PID output
void readCurrent(){
  running_average = running_average*0.9999 + 0.0001 * ((double)analogRead(A2));
  unsigned long currentTime = millis();
  if (currentTime - lastTime >= sampleTime) {
    // Read the current value from the sensor
    speed_pwm = (running_average - 271) * (255-128)/(290-271) + 128;
    // Compute the PID output
    pid.compute();
    analogWrite(enA, output * 255);
    Serial.write((byte*) &running_average, sizeofvar);
    lastTime = currentTime;
  }
}
