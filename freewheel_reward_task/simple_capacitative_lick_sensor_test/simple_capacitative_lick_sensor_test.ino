#include <CapacitiveSensor.h>

CapacitiveSensor cs = CapacitiveSensor(10,3);

byte lick = 0;
long th = 500;

void setup(){
  
}


void loop (){
  long val = cs.capacitiveSensor(30);
  lick = lick || (val > th);
}
