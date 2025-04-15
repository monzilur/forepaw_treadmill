/*
 This sketch shows how to retrieve frame capture data. It generates an asci image of what the camera sees.
 */

#include <ADNS3080.h>

// SPI pins:
#define PIN_RESET     9        
#define PIN_CS        10
//
//#define PIN_RESET     3        
//#define PIN_CS        4

ADNS3080 <PIN_RESET, PIN_CS> sensor;

// Convert a pixel into a character
// char pixelSymbol(int k) {
//   constexpr char scale[] = "#987654321-,.'` ";        // 16 characters
//   return scale[k >> 4];                               // Divide uint8_t by 4
// }

int incoming_byte = 0;
// Array to store frame
uint8_t frame[ADNS3080_PIXELS][ADNS3080_PIXELS];    // The number of pixels are included in the header file. Nx = Ny = 30


void setup() {
  sensor.setup();
  Serial.begin(115200);
}


void loop() {
  // Retrieve frame
  sensor.frameCapture( frame );

  if (Serial.available()){
    incoming_byte = Serial.read();
    if (incoming_byte == 49){
      Serial.write((byte*) &frame, ADNS3080_PIXELS * ADNS3080_PIXELS);
    }
  }
  // Serial.write((byte*) &frame, ADNS3080_PIXELS * ADNS3080_PIXELS);
  delay(5);
}
