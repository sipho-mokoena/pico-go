from machine import Pin
import utime
from lib.utils.test import run_test


class NECRemote:
    def __init__(self, pin=5):
        self.ir = Pin(pin, Pin.IN)

    def read_key(self):
        # Returns integer key code, 'repeat', or None
        if self.ir.value() == 0:
            count = 0
            while self.ir.value() == 0 and count < 100:  # 9ms
                count += 1
                utime.sleep_us(100)
            if count < 10:
                return None
            count = 0
            while self.ir.value() == 1 and count < 50:  # 4.5ms
                count += 1
                utime.sleep_us(100)
            idx = 0
            cnt = 0
            data = [0, 0, 0, 0]
            for _ in range(32):
                count = 0
                while self.ir.value() == 0 and count < 10:  # 0.56ms
                    count += 1
                    utime.sleep_us(100)
                count = 0
                while self.ir.value() == 1 and count < 20:  # 0:0.56ms 1:1.69ms
                    count += 1
                    utime.sleep_us(100)
                if count > 7:
                    data[idx] |= 1 << cnt
                if cnt == 7:
                    cnt = 0
                    idx += 1
                else:
                    cnt += 1
            if data[0] + data[1] == 0xFF and data[2] + data[3] == 0xFF:
                return data[2]
            else:
                return "repeat"
        return None


def test(duration_s=10):
    """Test IR remote key detection."""
    ir = NECRemote()

    def _test_iteration():
        k = ir.read_key()
        if k is not None:
            print("IR key: %s" % str(k))

    run_test("IR Remote", duration_s, _test_iteration, interval_ms=10)
