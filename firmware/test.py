from driver.motor import test as test_motor
from driver.ultrasonic import test as test_ultrasonic
from driver.battery import test as test_battery
from driver.buzzer import test as test_buzzer
from driver.ir_obstacle import test as test_ir_obstacle
from driver.ir_remote import test as test_ir_remote
from driver.line_sensor import test as test_line_sensor
from driver.ws2812 import test as test_ws2812
from driver.lcd_st7789 import test as test_lcd_st7789
from driver.bluetooth_uart import test as test_bluetooth_uart

if __name__ == "__main__":
    test_motor()
    test_ultrasonic(duration_s=15)
    test_battery()
    test_buzzer()
    test_ir_obstacle()
    test_ir_remote()
    test_line_sensor()
    test_ws2812()
    test_lcd_st7789()
    test_bluetooth_uart()
