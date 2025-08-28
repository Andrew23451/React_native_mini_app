import network, socket, time, json
from machine import Pin, PWM

# --- Wi-Fi ---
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

# --- Servo setup ---
servo = PWM(Pin(3))
servo.freq(50)  # 50 Hz standard servo frequency

def servo_angle(angle):
    # Map 0–180° to duty cycle range (0.5 ms – 2.5 ms pulse)
    min_duty = 1000   # ~0.5 ms
    max_duty = 9000   # ~2.5 ms
    duty = int(min_duty + (angle / 180) * (max_duty - min_duty))
    servo.duty_u16(duty)

# --- HTTP helpers ---
def http_response(conn, code=200, ctype="application/json", body="{}"):
    msg = "HTTP/1.1 %d OK\r\nContent-Type: %s\r\nAccess-Control-Allow-Origin: *\r\nContent-Length: %d\r\n\r\n%s" % (
        code, ctype, len(body), body)
    conn.sendall(msg)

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

# --- Server loop ---
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(addr)
s.listen(1)

while True:
    conn, _ = s.accept()
    try:
        req = conn.recv(1024)
        method, path = parse_request(req)
        if not method:
            http_response(conn, 400, "text/plain", "Bad Request")
            continue

        if path.startswith("/servo"):
            angle = int(query_value(path, "angle", "90"))
            angle = max(0, min(180, angle))
            servo_angle(angle)
            http_response(conn, 200, "application/json",
                          json.dumps({"servo_angle": angle}))
        else:
            http_response(conn, 200, "text/plain",
                          "Endpoint:\n/servo?angle={0-180}")
    except Exception as e:
        http_response(conn, 500, "text/plain", "Error: %s" % e)
    finally:
        conn.close()
