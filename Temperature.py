from machine import ADC, Pin
import time
import math

adc = ADC(Pin(26))
B = 4275000 # coeficient Beta
R0 = 100000  # rezistor de referință 100k
T0 = 298.15  # 25 °C în Kelvin


def read_temperature():
    value = adc.read_u16()
    a = value / 65535.0 * 1023.0 # Scara ADC 16-bit
    R = 1023.0 / a - 1.0
    R = R0 * R
    T = 1.0 / (math.log(R / R0) / B + 1.0 / T0)  # Convert to Kelvin
    T -= 273.15  # Convert to Celsius
    return T


while True:
    temp = read_temperature()
    if temp > 20 and temp < 35:
        print(f"Temperature: {temp:.2f} °C")
    else:
        print("Temperature out of range")
    time.sleep(1)