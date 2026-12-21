import eventlet
eventlet.monkey_patch()

from flask import Flask, render_template
from flask_socketio import SocketIO

import serial
import serial.tools.list_ports
import time
from threading import Thread
import traceback
import sys

latest_sensor_data = {}

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

def find_arduino_port():
    ports = serial.tools.list_ports.comports()
    for p in ports:
        if 'Arduino' in p.description or 'ttyACM' in p.device or 'ttyUSB' in p.device:
            print(f"Arduino found at {p.device}")
            return p.device
    raise IOError("Arduino not found")
ser = None
try:
    ser = serial.Serial(find_arduino_port(), 115200, timeout=0.1)
except Exception as e:
    traceback.print_exc()
    print(f"[WARNING] Arduino not found: {e}")
    print("[INFO] Starting in OFFLINE mode")
    ser = None

@app.route('/')
def index():
    return render_template('index.html')

def parse_float(s):
    try:
        return float(s)
    except:
        return float('nan')

def read_serial():
    global latest_sensor_data, ser
    while True:
        try:
            # Try to reconnect if disconnected or never connected
            if ser is None or not ser.is_open:
                try:
                    port = find_arduino_port()
                    ser = serial.Serial(port, 115200, timeout=0.1)
                    print(f"[INFO] Arduino reconnected on {port}")
                except Exception:
                    time.sleep(5)
                    continue
            
            # Only read if we have a valid open connection
            if ser and ser.in_waiting:
                line = ser.readline().decode('utf-8', errors='replace').strip()
                if len(line.split(',')) == 15:  # Arduino CSV columns without float
                    floats = [parse_float(x) for x in line.split(',')]
                    latest_sensor_data = {
                        "t1": floats[0], "h1": floats[1], "vpd1": floats[2],
                        "t2": floats[3], "h2": floats[4], "vpd2": floats[5],
                        "ph_raw": floats[6], "ph_voltage": floats[7], "ph": floats[8],
                        "tds_raw": floats[9], "tds_voltage": floats[10], "ec": floats[11],
                        "tds_ppm": floats[12], "eco2": floats[13], "tvoc": floats[14]
                    }
                    socketio.emit('sensors', latest_sensor_data)
                    
        except Exception as e:
            print(f"[ERROR] Serial read failed: {e}")
            ser = None  # Reset connection state
            time.sleep(2)
        
        time.sleep(0.1)
def run_flask():
    try:
        socketio.run(app, host='0.0.0.0', port=5000)
    except Exception:
        traceback.print_exc()

Thread(target=run_flask, daemon=True).start()
Thread(target=read_serial, daemon=True).start()

# keep main thread alive
while True:
    time.sleep(1)
