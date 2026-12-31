// Turns an Arduino Uno R3 into a programming cable for the Biltema 49-260: 9600 baud, both to the computer and to the radio.
// The wiring is in docs/uno-cable.md.
//
// The tip of the 2.5 mm plug (A0) takes data to the radio, but it is also the transmit button. The Uno only pulls it to
// ground, and never drives it to 5 V. A 470 ohm resistor to 3.3 V lifts it again, because the radio is too weak to do it in time.
#include <Arduino.h>

#ifndef __AVR_ATmega328P__
#error "Made for the Uno R3 with an ATmega328P"
#endif

const uint8_t TO_RADIO = 1 << 0;         // A0 on PORTC, the tip
const uint8_t FROM_RADIO = 1 << 1;       // A1 on PORTC, the ring
const uint16_t BIT_TIME = F_CPU / 9600;  // clock cycles per bit

static void waitUntil(uint16_t t) { while ((int16_t)(TCNT1 - t) < 0) {} }

static void sendByte(uint8_t b) {
  uint16_t frame = (uint16_t)b << 1 | 0x200, t = TCNT1;  // start bit 0, eight bits, stop bit 1
  for (uint8_t i = 0; i < 10; i++, frame >>= 1) {
    if (frame & 1) DDRC &= ~TO_RADIO; else DDRC |= TO_RADIO;
    waitUntil(t += BIT_TIME);
  }
}

static uint8_t receiveByte() {  // called once the start bit has begun
  uint16_t t = TCNT1 + BIT_TIME / 2;
  uint8_t b = 0;
  for (uint8_t i = 0; i < 8; i++) {
    waitUntil(t += BIT_TIME);
    b = b >> 1 | (PINC & FROM_RADIO ? 0x80 : 0);
  }
  waitUntil(t + BIT_TIME);  // middle of the stop bit
  return b;
}

void setup() {
  DDRC &= ~(TO_RADIO | FROM_RADIO);
  PORTC = (PORTC & ~TO_RADIO) | FROM_RADIO;  // a weak pull-up keeps the line quiet when the plug is out
  TCCR1A = 0;
  TCCR1B = 1;  // counts every clock cycle
  Serial.begin(9600);
}

void loop() {
  if (Serial.available()) sendByte(Serial.read());
  else if (!(PINC & FROM_RADIO)) Serial.write(receiveByte());
}
