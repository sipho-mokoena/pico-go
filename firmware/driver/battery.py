from machine import ADC, Pin
from lib.utils.test import run_test


class Battery:
    def __init__(self, adc_pin=26, vref=3.3, divider=2.0):
        self.adc = ADC(Pin(adc_pin))
        self.vref = vref
        self.divider = divider
        self._last_v = None

    def voltage(self):
        # 16-bit read_u16 scaled to vref
        v = self.adc.read_u16() * self.vref / 65535 * self.divider
        self._last_v = v
        return v

    def percent(self, vmin=3.0, vmax=4.2):
        v = self.voltage() if self._last_v is None else self._last_v
        p = (v - vmin) * 100 / (vmax - vmin)
        if p < 0:
            p = 0
        if p > 100:
            p = 100
        return p


class Temperature:
    def __init__(self, adc_channel=4, vref=3.3):
        self.adc = ADC(adc_channel)
        self.vref = vref

    def temperature_c(self):
        reading = self.adc.read_u16() * self.vref / 65535
        # formula from Pico docs
        return 27 - (reading - 0.706) / 0.001721


def test(duration_s=10):
    """Test battery voltage and temperature readings."""
    bat = Battery()
    temp = Temperature()

    def _test_iteration():
        v = bat.voltage()
        p = bat.percent()
        t = temp.temperature_c()
        print("V=%.2fV, %%=%.1f, T=%.2fC" % (v, p, t))

    run_test("Battery", duration_s, _test_iteration, interval_ms=1000)
