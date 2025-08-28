from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER
from pngdec import PNG
display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)
png = PNG(display)
png.open_file("Games.png")
png.decode(0, 0)
display.update()