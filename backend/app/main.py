import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import json

from backend.app.database.models import init_db
from backend.app.api.endpoints import router as api_router
from backend.app.services.inference_service import inference_service

app = FastAPI(
    title="PaperPilot AI - Explainable Grade-Change Intelligence",
    description="Industrial decision-support system forecasting Basis Weight deviations and recommending safe setpoints during paper machine grade transitions.",
    version="1.0.0"
)

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

@app.on_event("startup")
def on_startup():
    init_db()
    print("Database tables initialized.")
    # Async pre-train & initialize inference engine
    try:
        inference_service.initialize_system()
    except Exception as e:
        print(f"Startup initialization note: {e}")

@app.get("/")
def root():
    return {
        "system": "PaperPilot AI Backend",
        "status": "ONLINE",
        "docs": "/docs",
        "version": "1.0.0"
    }

@app.websocket("/ws/live")
async def websocket_live_feed(websocket: WebSocket):
    """
    WebSocket endpoint streaming 1-second real-time simulator ticks and live dashboard payloads.
    """
    await websocket.accept()
    print("WebSocket client connected.")
    try:
        while True:
            live_payload = inference_service.get_live_dashboard_state()
            await websocket.send_json(live_payload)
            await asyncio.sleep(1.0)
    except WebSocketDisconnect:
        print("WebSocket client disconnected.")
    except Exception as e:
        print(f"WebSocket error: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
