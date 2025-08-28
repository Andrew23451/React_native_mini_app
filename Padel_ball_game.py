from machine import Pin
from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from time import sleep
import random

display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)

# Dimensiuni ecran
W, H = display.get_bounds()

# Butoane
btn_left = Pin(13, Pin.IN, Pin.PULL_UP)
btn_right = Pin(15, Pin.IN, Pin.PULL_UP)
btn_continue = Pin(12, Pin.IN, Pin.PULL_UP)
btn_pause = Pin(14, Pin.IN, Pin.PULL_UP)


paused = False
# Culori
WHITE = display.create_pen(255, 255, 255)
BLACK = display.create_pen(0, 0, 0)
GREEN = display.create_pen(0, 255, 0)
RED = display.create_pen(255, 0, 0)

# Platforma
paddle_width = 55
paddle_height = 6
paddle_x = W // 2 - paddle_width // 2 # Centrat pe ecran
paddle_y = H - 20 # poziția deasupra bazei
paddle_speed = 4

# Mingea
ball_size = 5
ball_x = W // 2
ball_y = 20
ball_vx = 0
ball_vy = 2


def reset_ball():
    global ball_x, ball_y, ball_vx, ball_vy
    ball_x = random.randint(10, W - 10) # Poziție aleatorie pe lățime
    ball_y = 20
    ball_vx = random.choice([-1, 3]) # Direcție aleatorie
    ball_vy = 5
    # put the paddle back to the center
    global paddle_x
    paddle_x = W // 2 - paddle_width // 2

reset_ball()

def pause_button():
    if btn_pause.value() == 0:  # dacă butonul este apăsat
        while btn_pause.value() == 0:  # așteaptă eliberarea butonului
            sleep(0.05)
        return True
    return False

while True:
    # Mișcare platformă
    if btn_left.value() == 0:
        paddle_x -= paddle_speed # asigură că platforma nu iese din ecran
    if btn_right.value() == 0:
        paddle_x += paddle_speed # asigură că platforma nu iese din ecran
    paddle_x = max(0, min(W - paddle_width, paddle_x)) # limitare la margini

    prev_ball_x = ball_x
    prev_ball_y = ball_y

    # Mișcare minge
    ball_x += ball_vx # asigură că mingea nu iese din ecran
    ball_y += ball_vy # asigură că mingea nu iese din ecran

    # Coliziune cu marginile laterale
    if ball_x <= 0 or ball_x >= W - ball_size: # inversare direcție
        ball_vx = -ball_vx
        ball_vx *= 1.05 # accelerație
        ball_vy *= 1.05 # accelerație

    # Pause button
    if pause_button():
        paused = not paused
        if paused:
            RED = display.create_pen(255, 0, 0)
            display.set_pen(RED)
            text = "Paused"
            scale = 3
            text_width = display.measure_text(text, scale)
            display.text(text, (W - text_width) // 2, H // 2 - 20, scale=scale)
            display.update()
            while paused: # așteaptă până când se apasă din nou butonul de pauză
                if pause_button():
                    paused = False
                sleep(0.1)
        continue

    # Coliziune cu tavanul
    if ball_y - ball_size <= 0:
        ball_vy = -ball_vy
        ball_vx *= 1.05
        ball_vy *= 1.05

    if ball_vy > 0:  # doar dacă se mișcă în jos
    # verifică dacă mingea a trecut de la o poziție deasupra paletei la una dedesubt
        if prev_ball_y + ball_size <= paddle_y and ball_y + ball_size >= paddle_y:
        # verifică dacă mingea este pe lățimea paletei
            if paddle_x <= ball_x <= paddle_x + paddle_width:
                ball_vy = -ball_vy
                ball_vx *= 1.05
                ball_vy *= 1.05
                max_speed = 8
                ball_vx = max(-max_speed, min(max_speed, ball_vx))
                ball_vy = max(-max_speed, min(max_speed, ball_vy))


    # Dacă mingea cade jos, faci reset
    if ball_y > H:
        # game over
        RED = display.create_pen(255, 0, 0)
        display.set_pen(RED)
        text1 = "Game Over"
        scale1 = 3
        text1_width = display.measure_text(text1, scale1)
        display.text(text1, (W - text1_width) // 2, H // 2 - 20, scale=scale1)
        text2 = "Press A to continue"
        scale2 = 2
        text2_width = display.measure_text(text2, scale2)
        display.text(text2, (W - text2_width) // 2, H // 2 + 20, scale=scale2)
        display.update()
        while btn_continue.value() == 1: # așteaptă apăsarea butonului de continuare
            sleep(0.1)
        reset_ball()
    # Desenare
    display.set_pen(BLACK)
    display.clear()

    # Platforma
    display.set_pen(GREEN)
    display.rectangle(int(paddle_x), int(paddle_y), int(paddle_width), int(paddle_height))

    # Minge
    display.set_pen(WHITE)
    display.circle(int(ball_x), int(ball_y), ball_size)

    display.update()
    sleep(0.016)  # ~60 FPS
