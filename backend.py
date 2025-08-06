from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import json

app = FastAPI()
app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
def index():
    return FileResponse("frontend/index.html")


dashboards = set()

@app.websocket("/ws/dashboard")
async def dashboard_ws(ws: WebSocket):
    await ws.accept()
    dashboards.add(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        dashboards.remove(ws)

@app.websocket("/ws/logger")
async def logger_ws(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            raw = await ws.receive_text()
            try:
                data = json.loads(raw)
                # enviar a todos los dashboards conectados
                for client in list(dashboards):
                    await client.send_json(data)
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        pass

from fastapi import Request

@app.get("/ip")
async def get_ip(request: Request):
    return {
        "ip": request.client.host,
        "port": request.client.port
    }
