from machine import Pin, time_pulse_us
import time

class Ultrasonic:
    def __init__(self, trig_pin=4, echo_pin=5, timeout_us=30000):
        self.trig = Pin(trig_pin, Pin.OUT)
        self.echo = Pin(echo_pin, Pin.IN)
        self.timeout_us = timeout_us
        self.trig.value(0)
        time.sleep_ms(50)

    def measure_cm(self):
        # 10 us trigger pulse
        self.trig.value(0)
        time.sleep_us(2)
        self.trig.value(1)
        time.sleep_us(10)
        self.trig.value(0)

        # measure echo high pulse (us); -2/-1 indicate timeout
        t = time_pulse_us(self.echo, 1, self.timeout_us)
        if t < 0:
            return None
        # distance = speed of sound * time / 2
        return 343 * t * 1e-4 / 2
    

while True:
    sensor = Ultrasonic(trig_pin=4, echo_pin=5)
    distance = sensor.measure_cm()
    if distance is not None:
        print(f"Distance: {distance:.2f} cm")
    else:
        print("Timeout or error in measurement")
    time.sleep(1)  # Wait before the next measurement