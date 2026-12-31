# Make the cable yourself with an Arduino Uno

An Arduino Uno R3 can do the job of the Biltema cable. The program on the computer is the same. It has read and
written a real 49-260, and read exactly the same as the Biltema cable.

## Parts

| Qty | Part | Notes |
|---|---|---|
| 1 | Arduino Uno R3 | A board with 5 V pins and an ATmega328P. Other boards have not been tried |
| 1 | USB cable for the Uno | USB A to B |
| 1 | 2.5 mm stereo plug (three contacts: tip, ring, sleeve) | With screw terminals, or cut a cable with such a plug. It is thinner than a headphone plug |
| 2 | Resistor, 470 Ω | Yellow, violet, brown. ¼ W is enough |
| 1 | Small breadboard | Or solder the parts |
| 7 | Jumper wires | |

You also need a multimeter, to find the tip, ring and sleeve and to check the wiring.

## Wiring

![Wiring diagram](wiring-uno.svg)

| Uno | 2.5 mm plug |
|---|---|
| A0 | tip |
| 3.3V, through 470 Ω | tip, the same wire as A0 |
| A1, through 470 Ω | ring |
| GND | sleeve |

**Use the 3.3V pin, never 5V.** The tip takes data to the radio, but it is also the transmit button. The resistor to 3.3 V keeps the button
released.

## Put the program on the Uno

Do this once, **with the plug out of the radio**.

1. Download this project ([how](step-by-step.md#2-download-this-program)), and install the [Arduino IDE](https://www.arduino.cc/en/software).
2. Connect the Uno to the computer.
3. Open `arduino`, then `radio-cable`, and double-click **radio-cable.ino**.
4. At the top of the window, open **Select Board** and choose **Arduino Uno**. If the IDE offers to install something for the board, say yes.
5. Press the round button with an arrow (→), and wait until it says “Done uploading”.
6. Close the Arduino IDE. If it stays open, it can block the cable.

The same Uno program also works for the [Hunter F5](https://github.com/triise80/hunter-f5-programmer), which has its own two wires. Both sets
of wires can stay on the Uno, but connect only one radio at a time, and never put the 2.5 mm plug in the F5.

## Check before you connect the radio

With the Uno connected to USB and the plug out of the radio, measure DC voltage with the black probe on the sleeve:

- the tip should have about 3.3 V
- the ring should have between 3 and 5 V

If the tip has 0 V or 5 V, the wiring is wrong. Do not connect the radio.

## Every time you use it

1. Connect the Uno to USB **first**.
2. Turn the radio on, with the antenna on and a quiet channel. Do not leave it in the charger.
3. Push the plug all the way into the radio, and use the program as described in [the step-by-step guide](step-by-step.md).
4. When you are done, take the plug out of the radio **before** you unplug USB.

**Without power, the Uno presses the transmit button, and the radio sends with 5 W.** If the transmit light comes on by itself, take the
plug out of the radio.
