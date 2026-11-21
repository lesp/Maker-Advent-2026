import machine
import neopixel
import time
import random

time.sleep(5)

PIN = 5
NUM_LEDS = 64
BRIGHTNESS = 0.01

np = neopixel.NeoPixel(machine.Pin(PIN), NUM_LEDS)
np.fill((0, 0, 0))
np.write()

CHRISTMAS_COLOURS = [
    (255, 0, 0),       # red
    (0, 255, 0),       # green
    (0, 100, 0),       # darker green
    (255, 170, 0),     # gold
    (255, 147, 41),    # warm white
    (0, 0, 255),       # blue
    (220, 20, 60),     # crimson
]

def scale(colour):
    return tuple(int(c * BRIGHTNESS) for c in colour)

while True:
    pixel = random.randint(0, NUM_LEDS - 1)
    np[pixel] = scale(random.choice(CHRISTMAS_COLOURS))
    np.write()
    time.sleep_ms(100)