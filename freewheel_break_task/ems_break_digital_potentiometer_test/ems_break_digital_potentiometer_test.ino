#include <SPI.h>

const int chipSelectPin = 10;
int incomingByte = 0;
char pValue = 0;

void setup() {
  pinMode(chipSelectPin, OUTPUT);
  digitalWrite(chipSelectPin, HIGH); // Deselect the device by setting the CS pin HIGH
  SPI.begin();
  SPI.setBitOrder(MSBFIRST);
  SPI.setDataMode(SPI_MODE0);
  SPI.setClockDivider(SPI_CLOCK_DIV16); // Adjust the SPI clock frequency if needed
  Serial.begin(115200);
}

void loop() { 
  if (Serial.available() > 0) {
    // read the incoming byte:
    incomingByte = Serial.read();
    // depending on the usb input take one of the follwoing actions
    if (incomingByte > 0){
      pValue = incomingByte % 64;
      Serial.println(pValue, DEC);
      setPotentiometerValue(pValue);
    }
  }
}

void setPotentiometerValue(uint8_t value) {
  uint8_t command = 0x00; // R/~W and Register address bits are already 0
  command |= (value & 0x3F); // Mask the value to 6 bits and combine it with the command

  digitalWrite(chipSelectPin, LOW); // Select the device by setting the CS pin LOW
  SPI.transfer(command); // Send the command with the 6-bit value
  delay(10);
  digitalWrite(chipSelectPin, HIGH); // Deselect the device by setting the CS pin HIGH
}

