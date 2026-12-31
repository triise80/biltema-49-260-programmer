# Biltema 49-260 programmer

Program the hunting radio Biltema 49-260 (ProTracker, a Puxing PX-578) from your own computer, with the cable Biltema sells for it.
No CD drive and no old Windows computer needed. Works on macOS, Windows and Linux.

**New to this?** Follow [the step-by-step guide](docs/step-by-step.md). It takes no experience.

![The program window](docs/window.jpg)

- Read the radio, with a backup every time
- Add, change and remove channels, up to 128
- High or low power per channel, a separate transmit frequency, or receive only
- Tones (CTCSS and DCS) per channel, for receiving and transmitting
- Ready-made lists: hunting (Sweden and Norway), maritime VHF, sikringsradio and sanking
- Restore the channels from a backup

This is a hobby project. It is not connected to Biltema or Puxing, and you use it at your own risk.

## Parts

| Qty | Part | Notes |
|---|---|---|
| 1 | Programming cable [Biltema 40-979](https://www.biltema.no/) “Programvare ProTracker” | NOK 249 in 2026. Comes with a CD that you do not need |
| 1 | USB-C to USB-A adapter | Only if your computer has no USB-A |

## Wiring

With the Biltema cable there is nothing to solder. The diagram shows what is inside, in case you want to make your own.

![Wiring diagram](docs/wiring.svg)

| USB serial adapter, 3.3 V | 2.5 mm plug |
|---|---|
| TXD | tip |
| RXD | ring |
| GND | sleeve |

Only the Biltema cable has been tested with this program. The measurements are in [docs/protocol.md](docs/protocol.md).

## Start the program

You need [Python](https://www.python.org/downloads/) 3.9 or newer. Download this repository, and then:

- **Windows:** double-click `start.bat`
- **macOS and Linux:** run `./start.sh` in a terminal

The first start downloads [pyserial](https://pypi.org/project/pyserial/) into the folder `.venv`. The window opens in your
browser, but everything runs on your own computer. To look around without a radio, add `--demo`.

On Linux your user may need access to the port: `sudo usermod -aG dialout $USER`, then log out and in.
On Windows the cable may need the PL2303 driver from Prolific.

## Program the radio

1. Plug the cable into USB.
2. Turn the radio on, with the antenna on and a quiet channel. The radio can transmit short bursts while it is being programmed.
3. Remove the screw cover and push the 2.5 mm plug all the way in. Press **Read from radio**.
4. Change the list, or pick a **Channel list** and press **Add these channels**. Names can be six characters. Menu item 15 (NAME) on the
   radio shows the names in the display.
5. Press **Write to radio**. Leave the radio and the plug alone until it says “Done”.
6. Turn the radio off and on.

If something goes wrong, open the latest backup in the window and write it to the radio. If the cable locks up, unplug the USB end and
plug it in again.

## Tones

Tones let a radio ignore others on the same frequency. Each channel can have one of 50 CTCSS tones (`67.0`) or 104 DCS codes (`D023N`, or
`D023I` for inverted), and they can differ for receiving and transmitting. Pick from the list or type it. Empty means none.

**With a receive tone, the radio stays silent unless the other radio sends the same tone.** You can still disturb others, and be
disturbed by them.

## How it protects the radio

Every write does the same steps, and stops at the first mismatch:

1. Read the whole memory twice, and save a backup when both reads are equal.
2. Write the radio's own bytes back and verify. If that fails, nothing new has been written.
3. Write only the parts you changed, and verify the whole memory.

Only channels, names and the lists of used and scanned channels are changed, never settings or calibration.

## What has been tested

| | |
|---|---|
| Reading and writing | The same steps have read and programmed a real 49-260 with an earlier command line tool. This window has so far only been used with a simulated radio |
| High and low power | The bit is known from CHIRP and Puxing's software, but has not been measured on the air |
| Windows and Linux | Automatic tests only, not with a radio connected |
| Tones (CTCSS/DCS) | 67.0 Hz is what the factory channels 8–14 use. DCS, and which of the two tones is for receiving, are known from CHIRP and have not been tried on the air |

The protocol and the memory map are described in [docs/protocol.md](docs/protocol.md).

## Rules

Being able to program a frequency does not mean you may transmit on it. In Norway, for example, the hunting channels require a
licence, and maritime VHF requires a licence and a certificate. The Norwegian “sikringsradio” channels are for registered users,
and transmitting there can disturb emergency calls. Sources for the lists and who may use them are in
[docs/channels.md](docs/channels.md). Check the rules where you are.

## Development

```
python3 -m unittest discover -s tests
```

`programmer.py`, `common.py`, `templates.py` and `window.html` are identical in the
[Hunter F5 programmer](https://github.com/triise80/hunter-f5-programmer). Only `radio.py` and `demo.py` differ.

## Credits

The [CHIRP](https://chirpmyradio.com/) project documented the memory layout of the related PX-888K.

## License

[GPL-3.0-or-later](LICENSE)
