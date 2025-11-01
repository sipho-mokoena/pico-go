from machine import Pin
import utime
from lib.utils.test import run_test


class Buzzer:
    def __init__(self, pin=4):
        self.pin = Pin(pin, Pin.OUT)
        self.off()

    def on(self):
        self.pin.value(1)

    def off(self):
        self.pin.value(0)

    def beep(self, duration_ms=100):
        self.on()
        utime.sleep_ms(duration_ms)
        self.off()


def test(duration_s=10):
    """Test buzzer beeping."""
    b = Buzzer()

    def _test_iteration():
        b.beep(100)
        print("Beep")

    run_test("Buzzer", duration_s, _test_iteration, interval_ms=300)
