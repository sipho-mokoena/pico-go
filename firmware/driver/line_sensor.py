from machine import Pin
import time
import rp2
from lib.utils.test import run_test


@rp2.asm_pio(
    out_shiftdir=0,
    autopull=True,
    pull_thresh=12,
    autopush=True,
    push_thresh=12,
    sideset_init=(rp2.PIO.OUT_LOW),
    out_init=rp2.PIO.OUT_LOW,
)
def spi_cpha0():
    out(pins, 1).side(0x0)[1]
    in_(pins, 1).side(0x1)[1]


class TRSensor:
    def __init__(self):
        self.numSensors = 5
        self.calibratedMin = [0] * self.numSensors
        self.calibratedMax = [1023] * self.numSensors
        self.last_value = 0
        self.Clock = 6
        self.Address = 7
        self.DataOut = 27
        self.CS = Pin(28, Pin.OUT)
        self.CS.value(1)
        self.sm = rp2.StateMachine(
            1,
            spi_cpha0,
            freq=4 * 200000,
            sideset_base=Pin(self.Clock, Pin.OUT),
            out_base=Pin(self.Address, Pin.OUT),
            in_base=Pin(self.DataOut, Pin.IN),
        )
        self.sm.active(1)

    def analog_read(self):
        value = [0] * (self.numSensors + 1)
        for j in range(0, self.numSensors + 1):
            self.CS.value(0)
            self.sm.put(j << 28)
            value[j] = self.sm.get() & 0xFFF
            self.CS.value(1)
            value[j] >>= 2
        time.sleep_ms(2)
        return value[1:]

    def calibrate(self):
        max_sensor_values = [0] * self.numSensors
        min_sensor_values = [0] * self.numSensors
        for j in range(0, 10):
            sensor_values = self.analog_read()
            for i in range(0, self.numSensors):
                if (j == 0) or max_sensor_values[i] < sensor_values[i]:
                    max_sensor_values[i] = sensor_values[i]
                if (j == 0) or min_sensor_values[i] > sensor_values[i]:
                    min_sensor_values[i] = sensor_values[i]
        for i in range(0, self.numSensors):
            if min_sensor_values[i] > self.calibratedMin[i]:
                self.calibratedMin[i] = min_sensor_values[i]
            if max_sensor_values[i] < self.calibratedMax[i]:
                self.calibratedMax[i] = max_sensor_values[i]

    def read_calibrated(self):
        value = 0
        sensor_values = self.analog_read()
        for i in range(0, self.numSensors):
            denominator = self.calibratedMax[i] - self.calibratedMin[i]
            if denominator != 0:
                value = (sensor_values[i] - self.calibratedMin[i]) * 1000 / denominator
            if value < 0:
                value = 0
            elif value > 1000:
                value = 1000
            sensor_values[i] = int(value)
        return sensor_values

    def read_line(self, white_line=0):
        sensor_values = self.read_calibrated()
        avg = 0
        sumv = 0
        on_line = 0
        for i in range(0, self.numSensors):
            value = sensor_values[i]
            if white_line:
                value = 1000 - value
            if value > 200:
                on_line = 1
            if value > 50:
                avg += value * (i * 1000)
                sumv += value
        if on_line != 1:
            if self.last_value < (self.numSensors - 1) * 1000 / 2:
                self.last_value = 0
            else:
                self.last_value = (self.numSensors - 1) * 1000
        else:
            self.last_value = avg / sumv
        return int(self.last_value), sensor_values


def test(duration_s=10):
    """Test line sensor analog readings."""
    trs = TRSensor()

    def _test_iteration():
        print(trs.analog_read())

    run_test("Line Sensor", duration_s, _test_iteration, interval_ms=200)
