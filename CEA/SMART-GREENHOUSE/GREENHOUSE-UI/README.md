# Greenhouse UI

`/core/greenhouse-ui` contains the static frontend for the greenhouse control dashboard.
It is intended to be served alongside `/core/greenhouse-controller` so users can monitor and control the system.

## Contents

- `index.html` — main dashboard UI
- `dashboard.js` — real-time status and controls
- `production-dashboard.html` — deployment-ready dashboard variant
- `shop.html` / `catalog.html` — optional catalog-style pages
- `nginx.conf` — sample static site configuration

## Run locally

Open `index.html` in your browser, or serve the folder with a static file server:

```bash
cd core/greenhouse-ui
python -m http.server 8080
```

Then browse to `http://localhost:8080`.

### Recommended local setup

1. Start the greenhouse controller backend:
   ```bash
   cd core/greenhouse-controller
   python -m venv venv
   venv\Scripts\python.exe -m pip install -r requirements.txt
   python app.py
   ```
2. Serve the UI folder:
   ```bash
   cd core/greenhouse-ui
   python -m http.server 8080
   ```
3. Open the UI at `http://localhost:8080` and ensure the backend is reachable at `/api/v1/`.

## Deployment

This UI can be deployed as a static site or reverse-proxied to `/core/greenhouse-controller`.
If using Nginx, point `root` to `/core/greenhouse-ui` and proxy `/api/` to the Flask backend.

## Integration

- The frontend is a static layer and expects the controller backend to serve API endpoints at `/api/v1/`.
- For production, proxy `/api/` requests to `core/greenhouse-controller` and serve static UI files from `core/greenhouse-ui`.
- Keep UI content separate from backend logic to preserve module boundaries.
