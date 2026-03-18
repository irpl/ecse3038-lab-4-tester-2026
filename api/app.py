from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

light_state = {"is_on": False}


class LightState(BaseModel):
    is_on: bool


@app.get("/api/state")
async def get_state():
    return light_state


@app.put("/api/state")
async def update_state(state: LightState):
    light_state["is_on"] = state.is_on
    return light_state


@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ESP32 Light Switch</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Barlow:wght@400;600;800&display=swap" rel="stylesheet">
    <style>
        *, *::before, *::after {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        :root {
            --bg: #0a0e13;
            --surface: #111820;
            --border: #1e2a36;
            --text: #c8d6e0;
            --text-dim: #5a6f80;
            --accent: #00e08e;
            --accent-glow: rgba(0, 224, 142, 0.25);
            --off-color: #ff3b5c;
            --off-glow: rgba(255, 59, 92, 0.25);
        }

        body {
            background: var(--bg);
            color: var(--text);
            font-family: 'Barlow', sans-serif;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }

        body::before {
            content: '';
            position: fixed;
            inset: 0;
            background-image:
                linear-gradient(rgba(0, 224, 142, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 224, 142, 0.03) 1px, transparent 1px);
            background-size: 40px 40px;
            pointer-events: none;
        }

        .container {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 40px;
        }

        .header {
            text-align: center;
        }

        .header h1 {
            font-family: 'Share Tech Mono', monospace;
            font-size: 1rem;
            letter-spacing: 0.15em;
            text-transform: uppercase;
            color: var(--text-dim);
            margin-bottom: 8px;
        }

        .header h2 {
            font-family: 'Share Tech Mono', monospace;
            font-size: 1.8rem;
            letter-spacing: 0.05em;
            color: var(--text);
        }

        /* Light bulb visual */
        .bulb-container {
            position: relative;
            width: 160px;
            height: 200px;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .bulb-glow {
            position: absolute;
            width: 180px;
            height: 180px;
            border-radius: 50%;
            background: radial-gradient(circle, var(--accent-glow) 0%, transparent 70%);
            opacity: 0;
            transition: opacity 0.5s ease;
        }

        .bulb-glow.on {
            opacity: 1;
        }

        .bulb {
            position: relative;
            z-index: 1;
            width: 100px;
            height: 130px;
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        .bulb-top {
            width: 100px;
            height: 100px;
            border-radius: 50%;
            border: 3px solid var(--border);
            background: var(--surface);
            transition: all 0.4s ease;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .bulb-top.on {
            border-color: var(--accent);
            background: rgba(0, 224, 142, 0.1);
            box-shadow: 0 0 30px var(--accent-glow), inset 0 0 20px var(--accent-glow);
        }

        .bulb-icon {
            font-size: 2.5rem;
            transition: all 0.4s ease;
        }

        .bulb-icon.off {
            opacity: 0.3;
        }

        .bulb-icon.on {
            opacity: 1;
        }

        .bulb-base {
            width: 50px;
            height: 25px;
            background: var(--border);
            border-radius: 0 0 8px 8px;
            margin-top: -2px;
        }

        /* Toggle switch */
        .switch-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 16px;
        }

        .switch {
            position: relative;
            width: 120px;
            height: 56px;
            cursor: pointer;
        }

        .switch input {
            opacity: 0;
            width: 0;
            height: 0;
        }

        .slider {
            position: absolute;
            inset: 0;
            background: var(--surface);
            border: 2px solid var(--border);
            border-radius: 28px;
            transition: all 0.4s ease;
        }

        .slider::before {
            content: '';
            position: absolute;
            height: 40px;
            width: 40px;
            left: 6px;
            bottom: 6px;
            background: var(--text-dim);
            border-radius: 50%;
            transition: all 0.4s ease;
        }

        input:checked + .slider {
            border-color: var(--accent);
            background: rgba(0, 224, 142, 0.08);
        }

        input:checked + .slider::before {
            transform: translateX(64px);
            background: var(--accent);
            box-shadow: 0 0 15px var(--accent-glow);
        }

        .switch-label {
            font-family: 'Share Tech Mono', monospace;
            font-size: 1.2rem;
            letter-spacing: 0.2em;
            transition: color 0.4s ease;
        }

        .switch-label.off {
            color: var(--off-color);
        }

        .switch-label.on {
            color: var(--accent);
        }

        /* Status card */
        .status-card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 6px;
            padding: 16px 28px;
            text-align: center;
        }

        .status-card .label {
            font-family: 'Share Tech Mono', monospace;
            font-size: 0.65rem;
            letter-spacing: 0.15em;
            text-transform: uppercase;
            color: var(--text-dim);
            margin-bottom: 4px;
        }

        .status-card .value {
            font-family: 'Share Tech Mono', monospace;
            font-size: 0.85rem;
            color: var(--text);
        }

        .endpoint-hint {
            font-family: 'Share Tech Mono', monospace;
            font-size: 0.7rem;
            color: var(--text-dim);
            margin-top: 8px;
            letter-spacing: 0.05em;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>ESP32 Light Switch</h1>
            <h2 id="titleText">LIGHT IS OFF</h2>
        </div>

        <div class="bulb-container">
            <div class="bulb-glow" id="bulbGlow"></div>
            <div class="bulb">
                <div class="bulb-top" id="bulbTop">
                    <span class="bulb-icon off" id="bulbIcon">💡</span>
                </div>
                <div class="bulb-base"></div>
            </div>
        </div>

        <div class="switch-container">
            <label class="switch">
                <input type="checkbox" id="toggle">
                <span class="slider"></span>
            </label>
            <span class="switch-label off" id="switchLabel">OFF</span>
        </div>

        <div class="status-card">
            <div class="label">API Endpoint</div>
            <div class="value">GET /api/state</div>
            <div class="endpoint-hint">Response: { "is_on": true | false }</div>
        </div>
    </div>

    <script>
        const toggle = document.getElementById('toggle');
        const bulbGlow = document.getElementById('bulbGlow');
        const bulbTop = document.getElementById('bulbTop');
        const bulbIcon = document.getElementById('bulbIcon');
        const switchLabel = document.getElementById('switchLabel');
        const titleText = document.getElementById('titleText');

        function updateUI(isOn) {
            toggle.checked = isOn;

            bulbGlow.classList.toggle('on', isOn);
            bulbTop.classList.toggle('on', isOn);
            bulbIcon.classList.toggle('on', isOn);
            bulbIcon.classList.toggle('off', !isOn);

            switchLabel.textContent = isOn ? 'ON' : 'OFF';
            switchLabel.classList.toggle('on', isOn);
            switchLabel.classList.toggle('off', !isOn);

            titleText.textContent = isOn ? 'LIGHT IS ON' : 'LIGHT IS OFF';
        }

        toggle.addEventListener('change', async () => {
            const isOn = toggle.checked;

            try {
                const res = await fetch('/api/state', {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ is_on: isOn })
                });
                const data = await res.json();
                updateUI(data.is_on);
            } catch (e) {
                console.error('Failed to update state:', e);
                toggle.checked = !isOn;
            }
        });

        // Poll to stay in sync
        async function poll() {
            try {
                const res = await fetch('/api/state');
                const data = await res.json();
                updateUI(data.is_on);
            } catch (e) {
                console.error('Poll failed:', e);
            }
        }

        poll();
        setInterval(poll, 2000);
    </script>
</body>
</html>
"""
