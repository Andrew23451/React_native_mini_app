from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from machine import Pin
import network
import time
import urequests

# --- Wi-Fi ---
SSID = "Internet"
PASSWORD = ""

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)
while not wlan.isconnected():
    time.sleep(0.5)

# --- Display ---
display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)
W, H = display.get_bounds()

# --- Buttons ---
btn_true = Pin(12, Pin.IN, Pin.PULL_UP)
btn_false = Pin(14, Pin.IN, Pin.PULL_UP)

# --- Colors ---
WHITE = display.create_pen(255, 255, 255)
BLACK = display.create_pen(0, 0, 0)
GREEN = display.create_pen(0, 255, 0)
RED = display.create_pen(255, 0, 0)

# --- Show message on Pico ---
def show_result(message, color):
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(color)
    display.text(message, 15, H//2 - 10, scale=3)
    display.update()

# --- Fetch questions ---
url = "https://opentdb.com/api.php?amount=10&difficulty=hard&type=boolean"
response = urequests.get(url)
data = response.json()
response.close()
questions = data['results']

def html_unescape(text):
    return text.replace("&quot;", '"').replace("&#039;", "'").replace("&amp;", "&")


# --- Quiz ---
for q in questions:
    question_text = html_unescape(q['question'])
    correct_answer = q['correct_answer']

    print("Question:", question_text)
    print("Press True button or False button")

    answered = False
    user_answer = None
    while not answered:
        if btn_true.value() == 0:
            user_answer = 'True'
            answered = True
        elif btn_false.value() == 0:
            user_answer = 'False'
            answered = True
        time.sleep(0.1)

    # print the result on Pico
    if user_answer == correct_answer:
        show_result("Correct!", GREEN)
    else:
        show_result("Wrong!", RED)

    time.sleep(2)
