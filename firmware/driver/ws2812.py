# WS2812 NeoPixel driver using PIO (GPIO22, 4 LEDs)
import array
from machine import Pin
import rp2
from lib.utils.test import run_test

NUM_LEDS = 4
PIN_NUM = 22


@rp2.asm_pio(
    sideset_init=rp2.PIO.OUT_LOW,
    out_shiftdir=rp2.PIO.SHIFT_LEFT,
    autopull=True,
    pull_thresh=24,
)
def ws2812():
    T1 = 2
    T2 = 5
    T3 = 3
    wrap_target()
    label("bitloop")
    out(x, 1).side(0)[T3 - 1]
    jmp(not_x, "do_zero").side(1)[T1 - 1]
    jmp("bitloop").side(1)[T2 - 1]
    label("do_zero")
    nop().side(0)[T2 - 1]
    wrap()


class NeoPixel:
    def __init__(self, pin=PIN_NUM, num=NUM_LEDS, brightness=0.8):
        self.pin = pin
        self.num = num
        self.brightness = brightness
        self.sm = rp2.StateMachine(0, ws2812, freq=8_000_000, sideset_base=Pin(PIN_NUM))
        self.sm.active(1)
        self.ar = array.array("I", [0 for _ in range(self.num)])
        self.BLACK = (0, 0, 0)
        self.RED = (255, 0, 0)
        self.YELLOW = (255, 150, 0)
        self.GREEN = (0, 255, 0)
        self.CYAN = (0, 255, 255)
        self.BLUE = (0, 0, 255)
        self.PURPLE = (180, 0, 255)
        self.WHITE = (255, 255, 255)
        self.COLORS = (
            self.BLACK,
            self.RED,
            self.YELLOW,
            self.GREEN,
            self.CYAN,
            self.BLUE,
            self.PURPLE,
            self.WHITE,
        )

    def pixels_show(self):
        dimmer_ar = array.array("I", [0 for _ in range(self.num)])
        for i, c in enumerate(self.ar):
            r = int(((c >> 8) & 0xFF) * self.brightness)
            g = int(((c >> 16) & 0xFF) * self.brightness)
            b = int((c & 0xFF) * self.brightness)
            dimmer_ar[i] = (g << 16) + (r << 8) + b
        self.sm.put(dimmer_ar, 8)

    def pixels_set(self, i, color):
        self.ar[i] = (color[1] << 16) + (color[0] << 8) + color[2]

    def pixels_fill(self, color):
        for i in range(len(self.ar)):
            self.pixels_set(i, color)

    def wheel(self, pos):
        if pos < 0 or pos > 255:
            return (0, 0, 0)
        if pos < 85:
            return (255 - pos * 3, pos * 3, 0)
        if pos < 170:
            pos -= 85
            return (0, 255 - pos * 3, pos * 3)
        pos -= 170
        return (pos * 3, 0, 255 - pos * 3)


def test(duration_s=10):
    """Test WS2812 LED color cycling."""
    strip = NeoPixel()
    color_index = [0]

    def _test_iteration():
        color = strip.COLORS[color_index[0] % len(strip.COLORS)]
        strip.pixels_fill(color)
        strip.pixels_show()
        print("LED: %s" % str(color))
        color_index[0] += 1

    run_test("WS2812", duration_s, _test_iteration, interval_ms=300)
