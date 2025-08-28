import network, socket, time, json
from machine import Pin

# --- LED setup ---
led = Pin("LED", Pin.OUT)  # LED onboard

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
    if "?" not in path: return default
    qs = path.split("?", 1)[1]
    for pair in qs.split("&"):
        if "=" in pair:
            k, v = pair.split("=", 1)
            if k == key: return v
    return default

# --- Server loop ---
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(addr)
s.listen(1)

led_state = 0  # 0 = OFF, 1 = ON

while True:
    conn, _ = s.accept()
    try:
        req = conn.recv(1024)
        method, path = parse_request(req)
        if not method:
            http_response(conn, 400, "text/plain", "Bad Request")
            continue

        if path.startswith("/get"):
            http_response(conn, body=json.dumps({"led": led_state}))

        elif path.startswith("/set"):
            val = int(query_value(path, "val", "0"))
            led_state = 1 if val > 0 else 0
            led.value(led_state)  # this controls the LED
            http_response(conn, 200, "text/plain", f"LED set to {led_state}")

        else:
            http_response(conn, 200, "text/plain",
                          "Use /get or /set?val=1|0 to control LED")
    except Exception as e:
        http_response(conn, 500, "text/plain", "Error: %s" % e)
    finally:
        conn.close()
