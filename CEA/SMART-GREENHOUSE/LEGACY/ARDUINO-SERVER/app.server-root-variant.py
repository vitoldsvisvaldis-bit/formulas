// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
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

try:
    ser = serial.Serial(find_arduino_port(), 115200, timeout=0.1)
except Exception:
    traceback.print_exc()
    sys.exit(1)

@app.route('/')
def index():
    return render_template('index.html')

def parse_float(s):
    try:
        return float(s)
    except:
        return float('nan')

def read_serial():
    global latest_sensor_data
    while True:
        try:
            if ser.in_waiting:
                line = ser.readline().decode('utf-8', errors='replace').strip()
                parts = line.split(',')
                if len(parts) == 15:  # Arduino CSV columns without float
                    floats = [parse_float(x) for x in parts]
                    latest_sensor_data = {
                        "t1": floats[0], "h1": floats[1], "vpd1": floats[2],
                        "t2": floats[3], "h2": floats[4], "vpd2": floats[5],
                        "ph_adc": floats[6], "ph_voltage": floats[7], "ph": floats[8],
                        "tds_adc": floats[9], "tds_voltage": floats[10], "ec": floats[11], "tds_ppm": floats[12],
                        "eco2": floats[13], "tvoc": floats[14]
                    }
                    socketio.emit('sensors', latest_sensor_data)
        except Exception:
            traceback.print_exc()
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
