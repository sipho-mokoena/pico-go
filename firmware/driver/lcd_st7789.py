from machine import Pin, SPI
import framebuf
from lib.utils.test import run_test


class ST7789(framebuf.FrameBuffer):
    def __init__(self):
        self.width = 240
        self.height = 135
        self.rst = Pin(12, Pin.OUT)
        self.bl = Pin(13, Pin.OUT)
        self.bl(1)
        self.cs = Pin(9, Pin.OUT)
        self.cs(1)
        self.spi = SPI(
            1, 10000_000, polarity=0, phase=0, sck=Pin(10), mosi=Pin(11), miso=None
        )
        self.dc = Pin(8, Pin.OUT)
        self.dc(1)
        self.buffer = bytearray(self.height * self.width * 2)
        super().__init__(self.buffer, self.width, self.height, framebuf.RGB565)
        self.init_display()
        self.WHITE = 0xFFFF
        self.BLACK = 0x0000
        self.GREEN = 0x001F
        self.RED = 0xF800
        self.BLUE = 0xFF00
        self.GBLUE = 0x07FF
        self.YELLOW = 0xFFE0

    def write_cmd(self, cmd):
        self.cs(1)
        self.dc(0)
        self.cs(0)
        self.spi.write(bytearray([cmd]))
        self.cs(1)

    def write_data(self, buf):
        self.cs(1)
        self.dc(1)
        self.cs(0)
        self.spi.write(bytearray([buf]))
        self.cs(1)

    def init_display(self):
        self.rst(1)
        self.rst(0)
        self.rst(1)
        self.write_cmd(0x36)
        self.write_data(0x70)
        self.write_cmd(0x3A)
        self.write_data(0x05)
        self.write_cmd(0xB2)
        for v in (0x0C, 0x0C, 0x00, 0x33, 0x33):
            self.write_data(v)
        self.write_cmd(0xB7)
        self.write_data(0x35)
        self.write_cmd(0xBB)
        self.write_data(0x19)
        self.write_cmd(0xC0)
        self.write_data(0x2C)
        self.write_cmd(0xC2)
        self.write_data(0x01)
        self.write_cmd(0xC3)
        self.write_data(0x12)
        self.write_cmd(0xC4)
        self.write_data(0x20)
        self.write_cmd(0xC6)
        self.write_data(0x0F)
        self.write_cmd(0xD0)
        self.write_data(0xA4)
        self.write_data(0xA1)
        self.write_cmd(0xE0)
        for v in (
            0xD0,
            0x04,
            0x0D,
            0x11,
            0x13,
            0x2B,
            0x3F,
            0x54,
            0x4C,
            0x18,
            0x0D,
            0x0B,
            0x1F,
            0x23,
        ):
            self.write_data(v)
        self.write_cmd(0xE1)
        for v in (
            0xD0,
            0x04,
            0x0C,
            0x11,
            0x13,
            0x2C,
            0x3F,
            0x44,
            0x51,
            0x2F,
            0x1F,
            0x1F,
            0x20,
            0x23,
        ):
            self.write_data(v)
        self.write_cmd(0x21)
        self.write_cmd(0x11)
        self.write_cmd(0x29)

    def show(self):
        self.write_cmd(0x2A)
        self.write_data(0x00)
        self.write_data(0x28)
        self.write_data(0x01)
        self.write_data(0x17)
        self.write_cmd(0x2B)
        self.write_data(0x00)
        self.write_data(0x35)
        self.write_data(0x00)
        self.write_data(0xBB)
        self.write_cmd(0x2C)
        self.cs(1)
        self.dc(1)
        self.cs(0)
        self.spi.write(self.buffer)
        self.cs(1)


def test(duration_s=10):
    """Test LCD display output."""
    lcd = ST7789()
    iteration = [0]

    def _test_iteration():
        lcd.fill(0xFFFF)
        lcd.text("PicoGo LCD Test", 10, 5, 0xFF00)
        lcd.text("Iteration: %d" % iteration[0], 10, 25, 0x07E0)
        lcd.text("Hardware OK", 10, 50, 0xF800)
        lcd.show()
        iteration[0] += 1

    run_test("LCD ST7789", duration_s, _test_iteration, interval_ms=1000)
