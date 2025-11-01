# TB6612FNG motor driver for PicoGo
# Pins follow the examples shipped in this repo
# PWMA=GPIO16, AIN2=17, AIN1=18, BIN1=19, BIN2=20, PWMB=21
from machine import Pin, PWM
from lib.utils.test import run_test


class Motor:
    def __init__(self, pwma=16, ain2=17, ain1=18, bin1=19, bin2=20, pwmb=21, freq=1000):
        self.PWMA = PWM(Pin(pwma))
        self.PWMA.freq(freq)
        self.AIN2 = Pin(ain2, Pin.OUT)
        self.AIN1 = Pin(ain1, Pin.OUT)
        self.BIN1 = Pin(bin1, Pin.OUT)
        self.BIN2 = Pin(bin2, Pin.OUT)
        self.PWMB = PWM(Pin(pwmb))
        self.PWMB.freq(freq)
        self.stop()

    def _clamp(self, speed):
        if speed > 100:
            return 100
        if speed < 0:
            return 0
        return int(speed)

    def _duty(self, pct):
        return int(self._clamp(pct) * 0xFFFF / 100)

    def forward(self, speed=50):
        speed = self._clamp(speed)
        self.PWMA.duty_u16(self._duty(speed))
        self.PWMB.duty_u16(self._duty(speed))
        self.AIN2.value(1)
        self.AIN1.value(0)
        self.BIN2.value(1)
        self.BIN1.value(0)

    def backward(self, speed=50):
        speed = self._clamp(speed)
        self.PWMA.duty_u16(self._duty(speed))
        self.PWMB.duty_u16(self._duty(speed))
        self.AIN2.value(0)
        self.AIN1.value(1)
        self.BIN2.value(0)
        self.BIN1.value(1)

    def left(self, speed=30):
        speed = self._clamp(speed)
        self.PWMA.duty_u16(self._duty(speed))
        self.PWMB.duty_u16(self._duty(speed))
        self.AIN2.value(0)
        self.AIN1.value(1)
        self.BIN2.value(1)
        self.BIN1.value(0)

    def right(self, speed=30):
        speed = self._clamp(speed)
        self.PWMA.duty_u16(self._duty(speed))
        self.PWMB.duty_u16(self._duty(speed))
        self.AIN2.value(1)
        self.AIN1.value(0)
        self.BIN2.value(0)
        self.BIN1.value(1)

    def stop(self):
        self.PWMA.duty_u16(0)
        self.PWMB.duty_u16(0)
        self.AIN2.value(0)
        self.AIN1.value(0)
        self.BIN2.value(0)
        self.BIN1.value(0)

    def set_motor(self, left, right):
        # signed percentages [-100..100]
        if left >= 0:
            self.AIN1.value(0)
            self.AIN2.value(1)
            self.PWMA.duty_u16(self._duty(left))
        else:
            self.AIN1.value(1)
            self.AIN2.value(0)
            self.PWMA.duty_u16(self._duty(-left))
        if right >= 0:
            self.BIN2.value(1)
            self.BIN1.value(0)
            self.PWMB.duty_u16(self._duty(right))
        else:
            self.BIN2.value(0)
            self.BIN1.value(1)
            self.PWMB.duty_u16(self._duty(-right))


# Hardware test


def test(duration_s=10):
    """Test motor movement sequences."""
    m = Motor()
    sequence = ["forward(50)", "backward(50)", "left(40)", "right(40)", "stop()"]
    seq_index = [0]

    def _test_iteration():
        cmd = sequence[seq_index[0] % len(sequence)]
        if "forward" in cmd:
            m.forward(50)
        elif "backward" in cmd:
            m.backward(50)
        elif "left" in cmd:
            m.left(40)
        elif "right" in cmd:
            m.right(40)
        elif "stop" in cmd:
            m.stop()
        print("Motor: %s" % cmd)
        seq_index[0] += 1

    run_test("Motor", duration_s, _test_iteration, interval_ms=500)
    m.stop()
