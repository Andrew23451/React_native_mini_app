from machine import Pin, PWM
from time import sleep

class Servo:
    def __init__(self, pin=3, min_us=500, max_us=2500, freq=50):
        self.pwm = PWM(Pin(pin))
        self.pwm.freq(freq)
        self.min_us = min_us
        self.max_us = max_us
        self.us_range = max_us - min_us

    def angle(self, deg):
        deg = max(0, min(120, int(deg)))
        us = self.min_us + self.us_range * deg // 120
        # duty_u16 for RP2040: duty = us / period * 65535
        period_us = 1_000_000 // self.pwm.freq()   # 20,000 us at 50 Hz
        duty = int(us * 65535 // period_us)
        self.pwm.duty_u16(duty)


while True:
    servo = Servo(min_us = 900, max_us = 2100)
    for angle in range(0, 120, 10):
        servo.angle(angle)
        sleep(0.5)
    for angle in range(120, 0, -10):
        servo.angle(angle)
        sleep(0.5)



