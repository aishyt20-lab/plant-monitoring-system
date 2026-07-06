"""
FastAPI server to receive data from ESP32.
Run alongside Streamlit: python api_server.py
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from utils.database import init_db, save_sensor_data, get_latest_sensor_data

app = FastAPI(title="Plant Monitor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()

class SensorData(BaseModel):
    temperature: float
    humidity: float
    moisture: int

@app.post("/api/sensor-data")
async def receive_data(data: SensorData):
    save_sensor_data(data.temperature, data.humidity, data.moisture)
    return {"status": "success"}

@app.get("/api/sensor-data")
async def get_data(limit: int = 50):
    return get_latest_sensor_data(limit)

@app.get("/")
async def root():
    return {"status": "Plant Monitor API Active"}

if __name__ == "__main__":
    uvicorn.run(app, host="192.168.2.41", port=3002)