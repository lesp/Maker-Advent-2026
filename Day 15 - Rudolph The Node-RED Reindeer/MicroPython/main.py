import network, socket, time, secrets
from machine import Pin

time.sleep(5)
pin = Pin(15, Pin.OUT)

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(secrets.SSID, secrets.PASSWORD)
while not wlan.isconnected():
    time.sleep(0.5)
print("IP:", wlan.ifconfig()[0])
if wlan.isconnected():
    for _ in range(3):
        pin.toggle()
        time.sleep(1)

s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("0.0.0.0", 80))
s.listen(1)

while True:
    conn, addr = s.accept()
    request = conn.recv(1024).decode()
    if "GET /toggle" in request:
        pin.toggle()
        print("TOGGLE")
    elif "GET /on" in request:
        pin.value(1)
    elif "GET /off" in request:
        pin.value(0)
    elif "GET /blink" in request:
        for _ in range(10):
            pin.toggle()
            print("BLINK")
            time.sleep(0.5)
        pin.value(0)
    conn.send("HTTP/1.0 200 OK\r\nContent-Type: text/plain\r\n\r\n")
    conn.send("pin=%d" % pin.value())
    conn.close()