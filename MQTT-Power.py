import subprocess
import ctypes
import threading
import socket
import time
import sys

MQTT_BROKER = "MQTT IP"
MQTT_PORT = MQTT-PORT
MQTT_USERNAME = "USERNAME"
MQTT_PASSWORD = "PASSWORD"
MQTT_TOPIC = "MQTT Topic"

def wait_for_network(timeout=60, retry_interval=5):
    print("Waiting for network connection...")
    start_time = time.time()
    while True:
        try:
            # Try resolving a hostname
            socket.gethostbyname("www.google.com")
            print("Network is up.")
            return
        except socket.gaierror:
            elapsed = time.time() - start_time
            if elapsed >= timeout:
                print("Timed out waiting for network.")
                return
            time.sleep(retry_interval)

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected to MQTT Broker.")
        client.subscribe(MQTT_TOPIC)
    else:
        print(f"Failed to connect. Code {rc}")

def on_message(client, userdata, msg):
    payload = msg.payload.decode().strip().lower()
    print(f"Received message on {msg.topic}: {payload}")
    if payload == "shutdown":
        threading.Thread(target=show_prompt("shutdown")).start()

def install_paho():
    package_name = "paho-mqtt"
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package_name])
        return "success"
    except subprocess.CalledProcessError as e:   
        return "failed"

def show_prompt(windowtype, message, title):

    if windowtype=="error":
        MB_OKCANCEL = 1
        IDCANCEL = 2
        response = ctypes.windll.user32.MessageBoxW(
            0,
            message,
            title,
            MB_OKCANCEL | 0x30  # MB_ICONWARNING
        )
        if response == IDCANCEL:
            return 0
        if response == MB_OKCANCEL:
            return 1

    if windowtype=="notify":
        MB_OKCANCEL = 1
        response = ctypes.windll.user32.MessageBoxW(
            0,
            message,
            title,
            0x0 | 0x30  # MB_ICONWARNING
        )

    if windowtype == "shutdown":
    # Schedule shutdown
        subprocess.call(["shutdown", "/s", "/t", "30"])
    # Show popup with OK (shutdown) and Cancel (abort)
        MB_OKCANCEL = 1
        IDCANCEL = 2
        response = ctypes.windll.user32.MessageBoxW(
            0,
            "This computer will shut down in 30 seconds.\nClick Cancel to abort.",
            "Shutdown Warning",
            MB_OKCANCEL | 0x30  # MB_ICONWARNING
        )
        if response == IDCANCEL:
            subprocess.call(["shutdown", "/a"])
        if response == MB_OKCANCEL:
            subprocess.call(["shutdown /s /soft /t 0"])


# Wait until network is connected
wait_for_network()

# check if Paho is installed
try:
    import paho.mqtt.client as mqtt
except:
    installconfirm = show_prompt("error", "Paho-MQTT not installed! \n Press okay to try to install", "Missing Python Libraries!")
    if installconfirm == 1:
        install = install_paho()
        if install == "success":
            show_prompt("notify", "Paho-MQTT successfuly installed", "Succesful install!")
            import paho.mqtt.client as mqtt
    else: 
        show_prompt("notify", "Failed to install paho-mqtt! \n run \"pip install paho-mqtt\" in cmd to install manually", "Install Failed!")

# Set up MQTT client
client = mqtt.Client()
client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
client.on_connect = on_connect
client.on_message = on_message

client.connect(MQTT_BROKER, MQTT_PORT, 60)
client.loop_forever()