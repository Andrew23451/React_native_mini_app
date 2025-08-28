from machine import Pin, PWM
from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from time import sleep

display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)

buzzer = PWM(Pin(0))
buzzer.deinit()
W, H = display.get_bounds()

NOTES = {
    'DO': 261,
    'RE': 294,
    'MI': 329,
    'FA': 349
}

buttons = {
    'DO': Pin(12, Pin.IN, Pin.PULL_UP),
    'RE': Pin(13, Pin.IN, Pin.PULL_UP),
    'MI': Pin(14, Pin.IN, Pin.PULL_UP),
    'FA': Pin(15, Pin.IN, Pin.PULL_UP)
}

WHITE = display.create_pen(255, 255, 255)
BLACK = display.create_pen(0, 0, 0)
GREY = display.create_pen(255, 102, 178)

def draw_piano():
    display.set_pen(BLACK)
    display.clear()

    white_key_width = 40   # mai mică lățime
    white_key_height = 80  # mai mică înălțime
    start_x = (W - (white_key_width * 4)) // 2 # centrat pe ecran
    start_y = (H - white_key_height) // 2 # centrat pe ecran

    # Taste albe
    for i in range(4):
        display.set_pen(WHITE)
        display.rectangle(start_x + i * white_key_width, start_y, white_key_width - 2, white_key_height)

    # Taste negre decorative
    black_key_width = 22
    black_key_height = 45
    black_positions = [start_x + 28, start_x + 65, start_x + 145]
    for x in black_positions:
        display.set_pen(BLACK)
        display.rectangle(x, start_y, black_key_width, black_key_height)

    display.update()

def play_note(freq):
    buzzer.init()
    buzzer.freq(freq)
    buzzer.duty_u16(30000)

def stop_note():
    buzzer.deinit()

def update_keys():
    white_key_width = 40
    white_key_height = 80
    start_x = (W - (white_key_width * 4)) // 2
    start_y = (H - white_key_height) // 2

    for i, note in enumerate(['DO', 'RE', 'MI', 'FA']): 
        if buttons[note].value() == 0:
            display.set_pen(GREY)
            display.rectangle(start_x + i * white_key_width, start_y, white_key_width - 2, white_key_height)
        else:
            display.set_pen(WHITE)
            display.rectangle(start_x + i * white_key_width, start_y, white_key_width - 2, white_key_height)

    # Redesenăm tastele negre decorative
    black_key_width = 22
    black_key_height = 45
    black_positions = [start_x + 28, start_x + 65, start_x + 105]
    for x in black_positions:
        display.set_pen(BLACK)
        display.rectangle(x, start_y, black_key_width, black_key_height)

    display.update()

draw_piano()

while True:
    pressed_notes = [note for note, btn in buttons.items() if btn.value() == 0]
    if pressed_notes:
        play_note(NOTES[pressed_notes[0]])
    else:
        stop_note()
    update_keys()
    sleep(0.05)
