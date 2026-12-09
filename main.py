import network
import socket
import time
import machine
import dht
from machine import Pin
from umqtt.simple import MQTTClient

# WiFi settings
SSID = ""IFTY KABIR
PASSWORD = ""iftyboss

# Student ID
STUDENT_ID = ""amk1013341

# MQTT settings
BROKER = "iot.research.hamk.fi"

TEMP_TOPIC = "HAMK/Fo/DHT22/" + STUDENT_ID + "/temperature"
HUM_TOPIC = "HAMK/Fo/DHT22/" + STUDENT_ID + "/humidity"

# DHT22 sensor
sensor = dht.DHT22(Pin(21))

# Pico W onboard LED
led = Pin("LED", Pin.OUT)
led.off()

# Connect to WiFi
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print("Connecting to WiFi...")

while not wlan.isconnected():
    time.sleep(1)

ip = wlan.ifconfig()[0]

print("WiFi connected!")
print("IP address:", ip)

# Connect to MQTT
mqtt = MQTTClient(
    "pico_dht22_" + STUDENT_ID,
    BROKER
)

mqtt.connect()

print("Connected to MQTT broker!")

# HTTP page
html = """<!DOCTYPE html>
<html>
<head>
    <title>DHT22 Control</title>
</head>
<body>
    <h1>FoCar DHT22 Control</h1>
    <form action="/send" method="GET">
        <button type="submit">
            Send Sensor Data
        </button>
    </form>
</body>
</html>
"""

# Start HTTP server
server = socket.socket()
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("0.0.0.0", 80))
server.listen(1)

print("HTTP server started!")
print("Open this address in your browser:")
print("http://" + ip)

while True:

    conn, addr = server.accept()

    request = conn.recv(1024)

    print("HTTP request received")

    if b"GET /send" in request:

        # Read DHT22 sensor
        sensor.measure()

        temperature = sensor.temperature()
        humidity = sensor.humidity()

        print("Temperature:", temperature)
        print("Humidity:", humidity)

        # Publish MQTT messages
        mqtt.publish(TEMP_TOPIC, str(temperature))
        print("Temperature message sent!")

        mqtt.publish(HUM_TOPIC, str(humidity))
        print("Humidity message sent!")

        # Turn LED on briefly
        led.on()
        time.sleep(0.5)
        led.off()

        print("LED turned off")

    # Send HTTP response
    response = "HTTP/1.1 200 OK\r\n"
    response += "Content-Type: text/html\r\n"
    response += "Connection: close\r\n\r\n"
    response += html

    conn.send(response.encode())
    conn.close()
