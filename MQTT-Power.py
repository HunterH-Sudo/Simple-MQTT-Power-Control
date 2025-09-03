import subprocess
import ctypes
import threading
import socket
import time
import sys
import os
import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

MQTT_BROKER = "192.168.2.80"
MQTT_PORT = 1883
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "default_user")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "default_pass")
MQTT_TOPIC = "pc/power"

MB_ICONWARNING = 0x30
MB_ICONERROR = 0x10
MB_ICONINFORMATION = 0x40

def wait_for_network(timeout=60, retry_interval=5):
    logging.info(f"Waiting for MQTT broker {MQTT_BROKER}:{MQTT_PORT}...")
    start_time = time.time()
    while True:
        try:
            with socket.create_connection((MQTT_BROKER, MQTT_PORT), timeout=5):
                logging.info("MQTT broker is reachable.")
                return
        except (OSError, socket.error):
            elapsed = time.time() - start_time
            if elapsed >= timeout:
                logging.warning("Timed out waiting for MQTT broker.")
                return
            time.sleep(retry_interval)

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        logging.info("Connected to MQTT Broker.")
        client.subscribe(MQTT_TOPIC)
    else:
        logging.error(f"Failed to connect. Code {rc}")

def on_message(client, userdata, msg):
    payload = msg.payload.decode().strip().lower()
    logging.info(f"Received message on {msg.topic}: {payload}")
    if payload == "shutdown":
        threading.Thread(target=show_prompt, args=("shutdown","This computer will shut down in 30 seconds.\nClick Cancel to abort.", "Shutdown Warning", MB_ICONERROR)).start()

def install_paho():
    package_name = "paho-mqtt"
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package_name])
        return "success"
    except subprocess.CalledProcessError as e:   
        return "failed"

def show_prompt(window_type, message, title, icon):
    IDOK = 1
    IDCANCEL = 2


    if window_type=="error":
        response = ctypes.windll.user32.MessageBoxW(
            0,
            message,
            title,
            IDOK | icon
        )
        if response == IDCANCEL:
            return 0
        if response == IDOK:
            return 1

    if window_type=="notify":
        IDOK = 0
        response = ctypes.windll.user32.MessageBoxW(
            0,
            message,
            title,
            IDOK | icon
        )

    if window_type == "shutdown":
    # Schedule shutdown
        subprocess.call(["shutdown", "/s", "/t", "30"])
    # Show popup with OK (shutdown) and Cancel (abort)
        IDOK = 1
        IDCANCEL = 2
        response = ctypes.windll.user32.MessageBoxW(
            0,
            message,
            title,
            IDOK | icon
        )
        if response == IDCANCEL:
            subprocess.call(["shutdown", "/a"])
        if response == IDOK:
            subprocess.call(["shutdown", "/s", "/t", "0"])
            


# Wait until network is connected
wait_for_network()

# Try importing paho
try:
    import paho.mqtt.client as mqtt
    logging.info("successfully founnd paho mqtt library")
# Try installing paho
except:
    logging.error("Failed to find paho mqtt library, asking user if they want to install")
    install_confirm = show_prompt("error", "Paho-MQTT not installed! \n Press okay to try to install", "Missing Python Libraries!",MB_ICONERROR)
    if install_confirm == 1:
        install = install_paho()
        if install == "success":
            logging.info("successfully install paho-mqtt")
            show_prompt("notify", "Paho-MQTT successfully installed \n Starting script", "Succesful install!", MB_ICONINFORMATION)
            import paho.mqtt.client as mqtt
    else: 
        logging.error("Failed to install paho-mqtt!")
        show_prompt("notify", "Failed to install paho-mqtt! \n run \"pip install paho-mqtt\" in cmd to install manually", "Install Failed!", MB_ICONERROR)
        sys.exit(1)

# Set up MQTT client
client = mqtt.Client()
client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
client.on_connect = on_connect
client.on_message = on_message

client.connect(MQTT_BROKER, MQTT_PORT, 60)
client.loop_forever()
