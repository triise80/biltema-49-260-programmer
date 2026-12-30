"""A fake 49-260 with the factory channels. Used by the tests and by `programmer.py --demo`."""

import radio

_SWEDISH = ("155.425", "155.475", "155.500", "155.525", "156.000", "155.400", "155.450")
_NORWEGIAN = ("143.900", "139.400", "143.350", "138.850", "143.250", "138.750")
_WITH_TONE = "ffffffffffffffff067006701800ffff01"  # 67.0 Hz
# Page 38 of the manual. The factory channels have no names, so these are ours.
FACTORY = ([(f"SVE {i}", f) for i, f in enumerate(_SWEDISH, 1)] + [(f"SVE{i}T", f) for i, f in enumerate(_SWEDISH, 1)]
           + [(f"JAKT {i}", f) for i, f in enumerate(_NORWEGIAN, 1)])


def factory_image():
    image = bytearray(b"\xff" * radio.SIZE)
    image[0x0C40:0x0C50] = b"PX-5281\xff" + bytes.fromhex("1340176013401760")
    image[0x0FC0:0x1000] = bytes(range(64))  # stands in for calibration, which is unique to each radio
    return radio.apply(bytes(image), [
        {"number": i, "name": name, "rx": f, "tx": f, "power": "high", "raw": _WITH_TONE if 8 <= i <= 14 else ""}
        for i, (name, f) in enumerate(FACTORY, 1)])


class FakeRadio:
    """Has the methods of serial.Serial that we use, and answers like a real 49-260."""

    def __init__(self, drops=None):
        self.memory, self.out, self.inside = bytearray(factory_image()), b"", False
        self.drops, self.written = drops, []  # drops: an address that is confirmed but not stored

    def reset_input_buffer(self):
        self.out = b""

    def read(self, count):
        data, self.out = self.out[:count], self.out[count:]
        return data

    def write(self, d):
        if d == b"BONLINE":
            self.inside, self.out = True, b"PX-5281\xff"
        elif not self.inside:
            pass
        elif d == b"E":
            self.inside, self.out = False, b"\x06"
        elif d[:1] == b"R":
            a = int.from_bytes(d[1:3], "big")
            self.out = b"W" + d[1:] + bytes(self.memory[a:a + d[3]])
        elif d[:1] == b"W" and len(d) == 4 + d[3]:
            a = int.from_bytes(d[1:3], "big")
            if a != self.drops:
                self.memory[a:a + d[3]] = d[4:]
            self.written.append(a)
            self.out = b"\x06"
