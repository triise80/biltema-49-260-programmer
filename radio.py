"""Biltema 49-260 (Puxing PX-578): protocol and memory. docs/protocol.md says what has been confirmed on a radio."""

import struct
import time
from contextlib import contextmanager

from common import NO_TONE, TONES, UNKNOWN_TONE, RadioError, check, to_mhz

NAME, SHORT_NAME = "Biltema 49-260", "49-260"
CABLE = "the Biltema cable or the Arduino Uno"
BAUD, STARTUP = 9600, 2.0  # an Uno restarts when the port is opened
PAUSE = 2.0          # between two sessions
CHANNELS, NAME_LENGTH, MHZ = 128, (0, 6), (134, 176)  # the factory channels have no names
RECEIVE_ONLY = True  # transmit frequency FF FF FF FF

SIZE, BLOCK = 0x1000, 64
WRITABLE = range(0, 0x0C40, BLOCK)  # channels, names and channel maps. Model, settings and calibration come after
VOLATILE = {0x0C69}  # selected channel. The radio writes it by itself
RECORD, NAMES, NAME_RECORD = 16, 0x0800, 8
IN_USE, SCAN = 0x0C20, 0x0C30       # one bit per channel, channel 1 is bit 0
EMPTY = b"\xff" * 4
BLANK = EMPTY * 3 + bytes.fromhex("1800ffff") + b"\1"  # no tones, high power, 25 kHz. Last byte: included in scan
HIGH = 0x10                         # byte 12
ACK = b"\x06"


@contextmanager
def session(port):
    """The radio is in programming mode inside the block, and is released whatever happens."""
    for _ in range(4):  # noise from the speaker line can spoil an attempt
        port.reset_input_buffer()
        port.write(b"BONLINE")
        if port.read(8).startswith(b"PX-5281"):
            break
    else:
        raise RadioError("The radio did not answer. Is it on, and is the plug pushed all the way in?")
    try:
        yield
    finally:
        port.write(b"E")
        port.read(1)
        time.sleep(PAUSE)


def read(port, progress):
    data = b""
    with session(port):
        for address in range(0, SIZE, BLOCK):
            head = struct.pack(">HB", address, BLOCK)
            port.write(b"R" + head)
            answer = port.read(4 + BLOCK)
            if len(answer) != 4 + BLOCK or answer[:4] != b"W" + head:
                raise RadioError(f"Reading stopped at 0x{address:04X}. Check the plug and try again.")
            data += answer[4:]
            progress(len(data) / SIZE)
    return data


def write_block(port, address, data):
    if address not in WRITABLE:
        raise RadioError(f"0x{address:04X} must not be written.")
    port.write(struct.pack(">cHB", b"W", address, BLOCK) + data)
    if port.read(1) != ACK:
        raise RadioError(f"The radio did not confirm 0x{address:04X}.")


def _parse_bcd(field):
    digits = bytes(field).hex()  # most significant pair first
    return int(digits) if digits.isdigit() else None


def _pack_frequency(hz):
    return bytes.fromhex(f"{hz // 10:08d}")


def _pack_tone(tone):
    """BCD, most significant pair first: 06 70 is 67.0 Hz, 80 23 is D023N and C0 23 is D023I."""
    if not tone:
        return NO_TONE
    if tone[0] != "D":
        return bytes.fromhex(tone.replace(".", "").zfill(4))
    return bytes([(0xC0 if tone[4] == "I" else 0x80) + int(tone[1]), int(tone[2:4], 16)])


_TONE_NAMES = {_pack_tone(tone): tone for tone in ("", *TONES)}


def _bit(image, table, number):
    return image[table + (number - 1) // 8] >> (number - 1) % 8 & 1


def _set_bit(image, table, number, value):
    address, bit = table + (number - 1) // 8, 1 << (number - 1) % 8
    image[address] = image[address] & ~bit | bit * value


def read_channels(image):
    channels = []
    for number in range(1, CHANNELS + 1):
        if not _bit(image, IN_USE, number):
            continue
        raw = image[(number - 1) * RECORD:number * RECORD]
        rx, tx = _parse_bcd(raw[:4]), _parse_bcd(raw[4:8])
        if rx is None or tx is None and raw[4:8] != EMPTY:
            raise RadioError(f"Slot {number} has a format this program does not know.")
        name = image[NAMES + (number - 1) * NAME_RECORD:][:NAME_LENGTH[1]]
        channels.append({"number": number, "name": "".join(chr(b) for b in name if 32 <= b < 127).rstrip(),
                         "rx": to_mhz(rx * 10), "tx": None if tx is None else to_mhz(tx * 10),
                         "power": "high" if raw[12] & HIGH else "low",
                         "rx_tone": _TONE_NAMES.get(raw[8:10], UNKNOWN_TONE),
                         "tx_tone": _TONE_NAMES.get(raw[10:12], UNKNOWN_TONE),
                         "raw": raw.hex() + f"{_bit(image, SCAN, number):02x}"})
    return channels


def apply(image, channels):
    """A new memory image with exactly the channels in the list. Everything else is as in `image`."""
    new = bytearray(image)
    new[:CHANNELS * RECORD] = b"\xff" * (CHANNELS * RECORD)
    new[NAMES:NAMES + CHANNELS * NAME_RECORD] = b"\xff" * (CHANNELS * NAME_RECORD)
    for table in (IN_USE, SCAN):
        new[table:table + CHANNELS // 8] = bytes(CHANNELS // 8)
    for c in check(channels, CHANNELS, NAME_LENGTH, MHZ, BLANK):
        raw = bytearray(c.raw[:RECORD])  # flags we do not touch are kept
        raw[:8] = _pack_frequency(c.rx) + (EMPTY if c.tx is None else _pack_frequency(c.tx))
        for start, tone in ((8, c.rx_tone), (10, c.tx_tone)):  # not in the order CHIRP says
            if tone != UNKNOWN_TONE:
                raw[start:start + 2] = _pack_tone(tone)
        raw[12] = raw[12] & ~HIGH | HIGH * (c.power == "high")
        new[(c.number - 1) * RECORD:c.number * RECORD] = raw
        start = NAMES + (c.number - 1) * NAME_RECORD
        new[start:start + NAME_RECORD] = c.name.encode().ljust(NAME_RECORD, b"\xff")
        _set_bit(new, IN_USE, c.number, 1)
        _set_bit(new, SCAN, c.number, c.raw[RECORD] & 1)
    return bytes(new)
