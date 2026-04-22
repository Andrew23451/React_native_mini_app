import network, socket, time, json, select
from machine import Pin, PWM, ADC
import math
from motor import Motor

# Temperature
adc = ADC(Pin(26))
R0 = 10000
BETA = 4275

def read_temperature():
    a = adc.read_u16()
    R = 65535.0 / a - 1.0
    R = R0 * R
    temperature = 1.0 / (math.log(R / R0) / BETA + 1.0 / 298.15) - 273.15
    return temperature

# Engine
m = Motor((8, 9))
current_speed = 0.0
speed_map = {"0": 0.0, "1": 0.2, "2": 0.4, "3": 0.7}

# Servo
servo = PWM(Pin(3))
servo.freq(50)

def servo_angle(angle):
    min_duty = 1000
    max_duty = 9000
    duty = int(min_duty + (angle / 180) * (max_duty - min_duty))
    servo.duty_u16(duty)

# Global attributions
servo_state = "off"
sweep_angle = 0
sweep_dir = 1
last_move = time.ticks_ms()
servo_amplitude = 0
servo_target_amplitude = 0

# The functions for the servo to work
def servo_sweep():
    global sweep_angle, sweep_dir, last_move, servo_amplitude
    now = time.ticks_ms()
    if time.ticks_diff(now, last_move) > 40:   #
        if servo_amplitude < servo_target_amplitude:
            servo_amplitude += 1               # if increasing by 1 will be a lot smoother
        elif servo_amplitude > servo_target_amplitude:
            servo_amplitude -= 1               

        sweep_angle += sweep_dir
        if sweep_angle > servo_amplitude:
            sweep_angle = servo_amplitude
            sweep_dir = -1
        elif sweep_angle < -servo_amplitude:
            sweep_angle = -servo_amplitude
            sweep_dir = 1

        servo_angle(90 + sweep_angle)
        last_move = now


# The WIFI Connection
SSID = "IPW-Users-2025"
PASSWORD = "ipwusers"

def wifi_connect():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(SSID, PASSWORD)
    while not wlan.isconnected():
        time.sleep(0.2)
    return wlan

wlan = wifi_connect()
HOST = wlan.ifconfig()[0]
print("Pico listening at http://%s:80" % HOST)

# Working with the HTTP and sockets
def http_response(conn, code=200, ctype="application/json", body="{}"):
    msg = "HTTP/1.1 %d OK\r\nContent-Type: %s\r\nAccess-Control-Allow-Origin: *\r\nContent-Length: %d\r\n\r\n%s" % (
        code, ctype, len(body), body)
    try:
        conn.sendall(msg)
    except:
        pass

def parse_request(req_bytes):
    try:
        head = req_bytes.decode().split("\r\n")[0]
        method, path, _ = head.split(" ")
        return method, path
    except:
        return None, None

def query_value(path, key, default=None):
    if "?" not in path:
        return default
    qs = path.split("?", 1)[1]
    for pair in qs.split("&"):
        if "=" in pair:
            k, v = pair.split("=", 1)
            if k == key:
                return v
    return default

# Non blocking server
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(addr)
s.listen(1)
s.setblocking(False)
connections = []

while True:
    r, _, _ = select.select([s] + connections, [], [], 0) # type: ignore
    for sock in r:
        if sock is s:
            try:
                conn, _ = s.accept()
                conn.setblocking(False)
                connections.append(conn)
            except:
                pass
        else:
            try:
                req = sock.recv(1024)
                if not req:
                    connections.remove(sock)
                    sock.close()
                    continue

                method, path = parse_request(req)

                if path and path.startswith("/set"):
                    temp_thr = float(query_value(path, "temp", "25"))
                    speed_req = query_value(path, "speed", None)
                    servo_req = query_value(path, "servo", "off")

                    # Read the temperature from the sensor
                    temp = read_temperature()

                    # Apply the logic on it
                    if temp < temp_thr:
                        current_speed = 0.0
                        servo_state = "off"
                    else:
                        servo_state = servo_req
                        if speed_req is not None:
                            current_speed = speed_map.get(speed_req, 0.0)
                        else:
                            current_speed = speed_map["1"]

                    servo_target_amplitude = 30 if servo_state == "on" else 0
                    m.speed(current_speed)

                    motor_status = f"{current_speed:.2f}" if current_speed > 0 else "OFF"

                    http_response(sock, 200, "application/json",
                                  json.dumps({
                                      "temp_actual": round(temp, 2),
                                      "temp_threshold": temp_thr,
                                      "motor": motor_status,
                                      "servo": servo_state
                                  }))

                elif path == "/status":
                    temp = read_temperature()
                    motor_status = f"{current_speed:.2f}" if current_speed > 0 else "OFF"
                    # Make sure that I create another HTTP Response in order to display
                    # the temperature on the app
                    http_response(sock, 200, "application/json",
                                  json.dumps({
                                      "temp_actual": round(temp, 2),
                                      "temp_threshold": 25,
                                      "motor": motor_status,
                                      "servo": servo_state
                                  }))
                else:
                    http_response(sock, 200, "text/plain",
                                  "Endpoints:\n/set?temp=25&speed=1&servo=on\n/status\n")

                connections.remove(sock)
                sock.close()
            except:
                connections.remove(sock)
                sock.close()

    servo_sweep()
