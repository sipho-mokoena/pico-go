# Infrared obstacle avoidance sensors driver
# Left=GPIO3, Right=GPIO2 based on examples
from machine import Pin
from lib.utils.test import run_test


class IROBST:
    def __init__(self, left=3, right=2, active_low=True):
        self.left = Pin(left, Pin.IN)
        self.right = Pin(right, Pin.IN)
        self.active_low = active_low

    def read_raw(self):
        return self.left.value(), self.right.value()

    def blocked(self):
        left_state, right_state = self.read_raw()
        if self.active_low:
            return (left_state == 0), (right_state == 0)
        return (left_state == 1), (right_state == 1)


def test(duration_s=10):
    """Test IR obstacle sensor readings."""
    sensor = IROBST()

    def _test_iteration():
        l_block, r_block = sensor.blocked()
        print("Left:%d Right:%d" % (l_block, r_block))

    run_test("IR Obstacle", duration_s, _test_iteration, interval_ms=200)
