import serial
import asyncio
import re
import json
import websockets
from datetime import datetime

# ⚠️ Ajusta el puerto si es diferente
SERIAL_PORT = "COM5"
BAUDRATE = 9600

# Regex para extraer el número desde líneas tipo "Distancia: 34.2 cm"
number_regex = re.compile(r"[-+]?\d*\.?\d+")

def parse_distance(line: str):
    m = number_regex.search(line.strip())
    return float(m.group()) if m else None

async def enviar_datos():
    uri = "ws://[::1]:8000/ws/logger"  # ← IPv6 loopback
    while True:
        try:
            async with websockets.connect(uri) as websocket:
                print("✅ WebSocket conectado (IPv6).")
                with serial.Serial(SERIAL_PORT, BAUDRATE, timeout=1) as ser:
                    print(f"📡 Escuchando Arduino en {SERIAL_PORT}...")
                    while True:
                        raw = ser.readline().decode("utf-8", errors="ignore")
                        distancia = parse_distance(raw)
                        if distancia is not None:
                            ts = datetime.now().isoformat(timespec="seconds")
                            mensaje = {"timestamp": ts, "distance_cm": distancia}
                            await websocket.send(json.dumps(mensaje))
                            print(f"🟢 Enviado: {mensaje}")
                        await asyncio.sleep(0.2)
        except Exception as e:
            print(f"🔁 Reconectando en 3 segundos... Error: {e}")
            await asyncio.sleep(3)

if __name__ == "__main__":
    asyncio.run(enviar_datos())
