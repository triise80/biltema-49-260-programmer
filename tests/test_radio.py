"""Memory format and protocol of the Biltema 49-260."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import demo  # noqa: E402
import radio  # noqa: E402
from common import RadioError  # noqa: E402

radio.PAUSE = 0


class Biltema(unittest.TestCase):
    def test_bytes_match_a_real_radio(self):
        image = demo.factory_image()
        self.assertEqual(image[:16].hex(), "1554250015542500ffffffff1800ffff")
        self.assertEqual(image[7 * 16:8 * 16].hex(), "1554250015542500067006701800ffff")
        self.assertEqual(image[0x800:0x808], b"SVE 1\xff\xff\xff")
        self.assertEqual(image[0xC20:0xC24].hex(), "ffff0f00")
        self.assertEqual(radio.apply(image, radio.read_channels(image)), image)

    def test_power_changes_only_its_own_bit(self):
        image = demo.factory_image()
        channels = radio.read_channels(image)
        self.assertEqual((channels[0]["tone"], channels[7]["tone"]), ("", "67.0"))
        channels[7]["power"] = "low"
        new = radio.apply(image, channels)
        self.assertEqual([(i, a, b) for i, (a, b) in enumerate(zip(image, new)) if a != b],
                         [(7 * 16 + 12, 0x18, 0x08)])

    def test_scan_and_receive_only(self):
        image = bytearray(demo.factory_image())
        image[radio.SCAN] &= ~2  # channel 2 is not included in scan
        channels = radio.read_channels(bytes(image))
        channels[0]["tx"] = None
        new = radio.apply(bytes(image), channels)
        self.assertEqual(new[4:8], b"\xff" * 4)
        self.assertEqual(new[radio.SCAN], 0xFD)
        self.assertIsNone(radio.read_channels(new)[0]["tx"])

    def test_factory_channels_have_no_names(self):
        image = bytearray(demo.factory_image())
        image[0x800:0x810] = b"\xff" * 8 + b"\x11" + b"\xff" * 7  # a real radio had a stray 11 in one name
        channels = radio.read_channels(bytes(image))
        self.assertEqual([c["name"] for c in channels[:3]], ["", "", "SVE 3"])
        self.assertEqual(radio.apply(bytes(image), channels)[0x800:0x810], b"\xff" * 16)

    def test_never_writes_outside_the_channels(self):
        fake = demo.FakeRadio()
        with radio.session(fake):
            for address in (0x0C40, 0x0FC0):
                with self.assertRaises(RadioError):
                    radio.write_block(fake, address, bytes(64))
        self.assertEqual(fake.written, [])


if __name__ == "__main__":
    unittest.main()
