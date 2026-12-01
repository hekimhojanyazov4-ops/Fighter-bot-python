import unittest
import uuid

from app.instance_lock import SingleInstance


class SingleInstanceTests(unittest.TestCase):
    def test_second_instance_cannot_acquire_existing_mutex(self):
        name = "FighterBotTest_" + uuid.uuid4().hex

        with SingleInstance(name) as first:
            with SingleInstance(name) as second:
                self.assertTrue(first.acquired)
                self.assertFalse(second.acquired)


if __name__ == "__main__":
    unittest.main()
