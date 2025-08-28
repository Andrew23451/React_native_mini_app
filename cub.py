from picographics import PicoGraphics, DISPLAY_PICO_EXPLORER

display = PicoGraphics(display=DISPLAY_PICO_EXPLORER)
W, H = display.get_bounds()

# culori
BG    = display.create_pen(10, 10, 15)
EDGE  = display.create_pen(255, 255, 255)
FACE1 = display.create_pen(60, 140, 255)   # fața frontală
FACE2 = display.create_pen(40, 100, 210)   # fața de sus
FACE3 = display.create_pen(30, 70, 170)    # fața laterală
FACE4 = display.create_pen(20, 50, 140)    # fața din spate

display.set_pen(BG)
display.clear()

# parametri cub
s  = 80
cx, cy = W // 2, H // 2 + 20
ox, oy = 40, -30

# colțuri față
x0 = cx - s // 2
y0 = cy - s // 2
ftl = (x0,     y0)
ftr = (x0 + s, y0)
fbl = (x0,     y0 + s)
fbr = (x0 + s, y0 + s)

# colțuri spate
x1 = x0 - ox
y1 = y0 + oy
btl = (x1,     y1)
btr = (x1 + s, y1)
bbl = (x1,     y1 + s)
bbr = (x1 + s, y1 + s)

try:
    # fața laterală dreapta
    display.set_pen(FACE3)
    display.triangle(ftr[0], ftr[1], fbr[0], fbr[1], bbr[0], bbr[1])
    display.triangle(ftr[0], ftr[1], bbr[0], bbr[1], btr[0], btr[1])

    # fața de sus
    display.set_pen(FACE2)
    display.triangle(btl[0], btl[1], btr[0], btr[1], ftr[0], ftr[1])
    display.triangle(btl[0], btl[1], ftr[0], ftr[1], ftl[0], ftl[1])

    # fața frontală
    display.set_pen(FACE1)
    display.rectangle(x0, y0, s, s)

    # fața din spate
    display.set_pen(FACE4)
    display.triangle(btl[0], btl[1], bbl[0], bbl[1], bbr[0], bbr[1])
    display.triangle(btl[0], btl[1], bbr[0], bbr[1], btr[0], btr[1])

except AttributeError:
    pass

# muchii față
display.set_pen(EDGE)
display.line(ftl[0], ftl[1], ftr[0], ftr[1])
display.line(ftr[0], ftr[1], fbr[0], fbr[1])
display.line(fbr[0], fbr[1], fbl[0], fbl[1])
display.line(fbl[0], fbl[1], ftl[0], ftl[1])

# muchii spate
display.line(btl[0], btl[1], btr[0], btr[1])
display.line(btr[0], btr[1], bbr[0], bbr[1])
display.line(bbr[0], bbr[1], bbl[0], bbl[1])
display.line(bbl[0], bbl[1], btl[0], btl[1])

# legături
display.line(ftl[0], ftl[1], btl[0], btl[1])
display.line(ftr[0], ftr[1], btr[0], btr[1])
display.line(fbl[0], fbl[1], bbl[0], bbl[1])
display.line(fbr[0], fbr[1], bbr[0], bbr[1])

display.update()
