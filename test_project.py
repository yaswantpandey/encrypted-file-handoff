import unittest
from unittest.mock import patch

import main as share


class ProjectTests(unittest.TestCase):
    def test_23_handoff(self):
        token, key = share.pack(b"data", 1)
        self.assertEqual(share.unpack(token, key), b"data")
        with self.assertRaises(ValueError):
            share.unpack(token, share.Fernet.generate_key().decode())
        with self.assertRaises(ValueError):
            share.unpack(token[:-10], key)
        with patch.object(share.time, "time", return_value=share.time.time() + 3601):
            with self.assertRaisesRegex(ValueError, "expired"):
                share.unpack(token, key)
