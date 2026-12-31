# Biltema 49-260: protocol and memory

Confirmed on one Biltema 49-260 in December 2026, both reading and writing, unless a line says otherwise. The radio is a
Puxing PX-578. The protocol was found by reading Puxing's PX-528 software, without running it. The memory map was compared with
the [CHIRP driver for the PX-888K](https://github.com/kk7ds/chirp/blob/master/chirp/drivers/puxing_px888k.py), which has the same layout.

## Messages

9600 baud, 8N1.

| Computer sends | Radio answers |
|---|---|
| `BONLINE` | `PX-5281` and `FF` |
| `52` (`R`), address (two bytes, high first), `40` | `57`, the same address and length, 64 bytes. No confirmation |
| `57` (`W`), address, `40`, 64 bytes | `06` |
| `45` (`E`) | `06`, and leaves programming mode |

Reading, writing and verifying are separate sessions with a pause of 2 seconds between them.

## Memory, 4096 bytes

| Address | Content | Written by this program |
|---|---|---|
| `0x0000` | 128 channels of 16 bytes | yes |
| `0x0800` | 128 names of 8 bytes. Six characters, padded with `FF` | yes |
| `0x0C00` | VFO | written back unchanged |
| `0x0C20` | channels in use, one bit each, channel 1 is bit 0 | yes |
| `0x0C30` | channels included in scan, same layout (from CHIRP) | yes |
| `0x0C40` | model and band limits, 134–176 MHz | never |
| `0x0C60` | settings. `0x0C69` is the selected channel, counted from 0, and the radio writes it by itself | never |
| `0x0C90`–`0x0F00` | FM radio, DTMF and 5-tone (from CHIRP) | never |
| `0x0FC0` | probably calibration | never |

## Channel, 16 bytes

| Byte | Content |
|---|---|
| 0–3 | receive frequency, BCD in units of 10 Hz, most significant pair first: `15 54 25 00` is 155.425 MHz |
| 4–7 | transmit frequency, same format. `FF FF FF FF` is receive only (from CHIRP) |
| 8–9 | **receive** tone. `06 70` is 67.0 Hz, `FF FF` is none. DCS has bit 7 set, and bit 6 when inverted (DCS is from CHIRP). Confirmed by changing menu item 13 (R-CDC) on a radio and reading it again. CHIRP has the two tones the other way around |
| 10–11 | transmit tone, same format |
| 12 | bit 4: high power. Bit 3: 25 kHz. Bits 0–1: busy channel lockout. `18` from the factory. **From CHIRP and the software, not measured on the air** |
| 13 | scrambler and signalling |
| 14–15 | not used |

## Cable

Measured on the Biltema cable without a radio: the tip rests at 3.4 V and falls when the computer sends, so it carries data to the
radio. The ring is held at 5.1 V by the cable and carries data from the radio. In the radio, both rest at 3.25 V.
The tip is also PTT, which is why the radio can transmit while it is being programmed.

An Arduino with 470 Ω from 3.3 V to the tip also got an answer from the radio. The tip needs that pull-up: without it, the line only
reached about 2.5 V, and the radio did not answer.
