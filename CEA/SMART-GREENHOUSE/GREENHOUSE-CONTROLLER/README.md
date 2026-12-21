# Greenhouse Controller Prototype

**Maturity:** prototype; target hardware integration and runtime behavior are not yet verified.  
**Evidence:** Python source parses; four tests cover selected control-model behavior only.  
**Not established:** production readiness, safe actuator operation, uptime, or field performance.

## Overview
`/core/greenhouse-controller` is an engineering prototype for greenhouse telemetry and control. Its production operation, reliability, and physical safety have not been established by the repository tests.
It combines:
- Arduino firmware: `firmware/IntegratedController.ino`
- IoT server: `app.py` with Flask + Socket.IO
- Web UI: `templates/index.html`

The service ingests Arduino sensor telemetry over serial, publishes real-time updates to the browser, and controls actuators using mode-based automation.

## Implemented/documented surfaces
- Flask service with a health endpoint.
- Namespaced API exposed at `/api/v1/*` for stable integrations.
- Logging and error handling paths.
- Serial reconnect and retry logic for Arduino connectivity.
- Optional Telegram bot for remote control and monitoring.

## Run in development
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy or create `.env.example` to `.env` and update values.
3. Start service:
   ```bash
   python app.py
   ```
4. Open UI in browser:
   ```text
   http://localhost:5000
   ```

## Docker deployment
Build and start via root compose:
```bash
docker-compose up --build
```

## Raspberry Pi + Nginx deployment
1. On Raspberry Pi install Python and Nginx:
   ```bash
   sudo apt update
   sudo apt install -y python3 python3-venv python3-pip nginx
   ```
2. Clone or copy `/core/greenhouse-controller` to the Pi and create a venv:
   ```bash
   cd /path/to/greenhouse-controller
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Set `HOST=127.0.0.1` in the `.env` file so the app listens only locally.
4. Copy `nginx.conf` to Nginx and enable it:
   ```bash
   sudo cp nginx.conf /etc/nginx/sites-available/greenhouse-controller.conf
   sudo ln -sf /etc/nginx/sites-available/greenhouse-controller.conf /etc/nginx/sites-enabled/greenhouse-controller.conf
   sudo nginx -t
   sudo systemctl restart nginx
   ```
5. Run the app:
   ```bash
   source venv/bin/activate
   python app.py
   ```
6. Open the UI in browser at:
   ```text
   http://<raspberry-ip>/
   ```

This proxy configuration preserves Socket.IO WebSocket upgrades for `/socket.io/` and forwards all other requests to the Python service. The example uses systemd commands; it is not an Alpine/OpenRC deployment procedure.

## Verification boundary

The control-algorithm tests are in `tests/test_control_algorithm.py` and run with:

```bash
python -m unittest -v tests.test_control_algorithm
```

These tests do not exercise the Flask API, serial wire format, firmware, physical sensors, relays, watchdogs, or emergency stop. Do not connect this prototype to unattended actuators without an independently verified hardware safety path.

## Configuration
Use `.env.example` to configure:
- `HOST`
- `PORT`
- `SERIAL_BAUD`
- `SERIAL_TIMEOUT`
- `TELEGRAM_TOKEN`
- `LOG_LEVEL`

## API Endpoints
- `GET /health` — service health check
- `GET /api/v1/info` — service metadata
- `GET /api/v1/get_states` — current automation state
- `POST /api/v1/auto` — enable/disable automation
- `POST /api/v1/toggle` — toggle relay output
- `POST /api/v1/button` — send button command
- `POST /api/v1/pump` — pump control
- `POST /api/v1/thyristor` — thyristor control
- `POST /api/v1/mode/config` — configure mode pins
- `GET /api/v1/light_config` — retrieve light config
- `POST /api/v1/light_config` — update light recipes
- `POST /api/v1/light/apply` — apply one light mode
- `POST /api/v1/light/apply_all` — apply one light mode across all planks
- `POST /api/v1/light/off` — turn all lights off
- `GET /api/v1/cycle/status` — cycle automation status
- `POST /api/v1/cycle/config` — configure growth cycle stages
- `POST /api/v1/cycle/start` — start the growth cycle
- `POST /api/v1/cycle/stop` — stop the growth cycle
- `POST /api/v1/cycle/lights_auto` — update light automation setting

## Arduino serial
The server expects 24 CSV values from the Arduino in the format produced by `firmware/IntegratedController.ino`.

