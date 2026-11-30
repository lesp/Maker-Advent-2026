# Inky Frame 7.3" Advent Calendar
# Shows a different image each day from 1st to 25th of the calendar month.
# Images are on the SD card, named frame0001.jpg to frame0025.jpg

import os
import time
import network
import ntptime
import sdcard
import jpegdec
import inky_frame
import secrets
from machine import Pin, SPI
from picographics import PicoGraphics, DISPLAY_INKY_FRAME_7 as DISPLAY

time.sleep(5)

# The month the calendar runs in: 11 for testing in November, 12 for the real thing
CALENDAR_MONTH = 11

# The last day that has an image: 27 for testing today, 25 for the real thing
LAST_DAY = 27

# Set to a number to force a day, or None for the real date
TEST_DAY = None

# Set to True while testing so the image redraws every time
FORCE_REDRAW = True

# Create the display and the JPEG decoder
graphics = PicoGraphics(display=DISPLAY)
jpeg = jpegdec.JPEG(graphics)

# Turn on the busy LED
inky_frame.led_busy.on()

# Connect to Wi-Fi, trying for up to 20 seconds
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(secrets.WIFI_SSID, secrets.WIFI_PASSWORD)

for _ in range(20):
    if wlan.isconnected():
        break
    time.sleep(1)

# Get the time from the internet.
# If that fails, use the time from the Inky Frame's battery backed RTC.
try:
    ntptime.settime()
    t = time.localtime()
    inky_frame.rtc.datetime((t[0], t[1], t[2], t[3], t[4], t[5], t[6]))
except OSError:
    inky_frame.pcf_to_pico_rtc()

# Mount the SD card
sd_spi = SPI(0, sck=Pin(18), mosi=Pin(19), miso=Pin(16))
sd = sdcard.SDCard(sd_spi, Pin(22))
os.mount(sd, "/sd")

# Work out today's date
year, month, day = time.localtime()[:3]
print(year, month, day)

# If testing, pretend it is a different day in the calendar month
if TEST_DAY:
    month = CALENDAR_MONTH
    day = TEST_DAY

# Only redraw if we haven't already drawn today's image
# (saves the screen refreshing every time the board wakes up)
today = "{}-{}-{}".format(year, month, day)
try:
    with open("last_day.txt") as f:
        last_day = f.read()
except OSError:
    last_day = ""

if FORCE_REDRAW:
    last_day = ""

# If it is 1st to LAST_DAY of the calendar month, show that day's image
if month == CALENDAR_MONTH and day <= LAST_DAY and today != last_day:
    print("Showing frame{:04d}.jpg".format(day))
    graphics.set_pen(inky_frame.WHITE)
    graphics.clear()
    jpeg.open_file("/sd/frame{:04d}.jpg".format(day))
    jpeg.decode(0, 0, jpegdec.JPEG_SCALE_FULL, dither=True)
    graphics.update()

    with open("last_day.txt", "w") as f:
        f.write(today)

# Turn off the busy LED
inky_frame.led_busy.off()

# Sleep until just after midnight (the longest sleep is 255 minutes)
t = time.localtime()
minutes_left = (23 - t[3]) * 60 + (60 - t[4])
inky_frame.sleep_for(min(minutes_left + 1, 255))