from machine import UART, Pin
import ujson
from lib.utils.test import run_test


class BTSerial:
    def __init__(self, uart_id=0, baud=115200):
        self.uart = UART(uart_id, baud)

    def read_json(self):
        s = self.uart.read()
        if s is None:
            return None
        try:
            return ujson.loads(s)
        except Exception:
            return None

    def send_state(self, key, value):
        msg = {key: value}
        self.uart.write(ujson.dumps(msg))


def test(duration_s=10):
    """Test Bluetooth UART echo."""
    bt = BTSerial()
    led = Pin(25, Pin.OUT)
    led.value(1)

    def _test_iteration():
        obj = bt.read_json()
        if obj is not None:
            bt.uart.write(ujson.dumps(obj))
            print("BT echo: %s" % str(obj))

    run_test("Bluetooth", duration_s, _test_iteration, interval_ms=50)
