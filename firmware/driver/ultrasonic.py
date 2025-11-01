# Ultrasonic distance sensor (HC-SR04 style) for PicoGo
# Trig=GPIO14, Echo=GPIO15
from machine import Pin
import utime
from lib.utils.test import run_test


class Ultrasonic:
    def __init__(self, trig=14, echo=15):
        self.trig = Pin(trig, Pin.OUT)
        self.echo = Pin(echo, Pin.IN)
        self.trig.value(0)
        utime.sleep_ms(2)

    def distance_cm(self, timeout_us=30_000):
        # Send 10us pulse
        self.trig.value(1)
        utime.sleep_us(10)
        self.trig.value(0)
        # Wait for echo high with timeout
        ts = utime.ticks_us()
        while self.echo.value() == 0:
            if utime.ticks_diff(utime.ticks_us(), ts) > timeout_us:
                return None
        start = utime.ticks_us()
        while self.echo.value() == 1:
            if utime.ticks_diff(utime.ticks_us(), start) > timeout_us:
                break
        end = utime.ticks_us()
        # time difference in us -> distance cm
        dur = utime.ticks_diff(end, start)
        return (dur * 0.0343) / 2


def test(duration_s=10):
    """Test ultrasonic distance sensor readings."""
    u = Ultrasonic()

    def _test_iteration():
        d = u.distance_cm()
        if d is None:
            print("Distance: timeout")
        else:
            print("Distance: %6.2f cm" % d)

    run_test("Ultrasonic", duration_s, _test_iteration, interval_ms=1000)
