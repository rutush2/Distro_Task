import asyncio
import random
import time
from datetime import datetime
from typing import Dict, List
from fastapi import FastAPI, APIRouter
from fastapi.responses import HTMLResponse
from .schema import WorkerStats, Task
from collections import deque


app = FastAPI()
router = APIRouter()

active_workers = {}
tasks_db = {}
pending_ids = deque()
stop_signals = set()


@app.get("/dashboard", response_class=HTMLResponse)
@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    worker_cards = ""
    registered_ids = [t.worker_id for t in tasks_db.values()]
    live_ids = list(active_workers.keys())
    all_ids = sorted(list(set(registered_ids + live_ids)))

    for wid in all_ids:
        data = active_workers.get(wid)
        if data:
            ram = data["stats"].get("ram_usage", 0.0)
            status, color = "● LIVE", "#34d399"
        else:
            ram, status, color = 0.0, "○ API REGISTERED", "#9ca3af"

        worker_cards += f"""
        <div style="border: 1px solid #444; padding: 15px; margin: 10px; border-radius: 10px; background: #1e293b; min-width: 200px;">
            <h3>Node: {wid}</h3>
            <div style="color: {color}; font-weight: bold;">{status}</div>
            <div style="color: #34d399;">RAM: {ram}%</div>
        </div>
        """
    return f"<html><head><meta http-equiv='refresh' content='2'></head><body style='background:#0f172a; color:white; padding:20px;'><h1>Live Monitor</h1><div style='display:flex; flex-wrap:wrap;'>{worker_cards}</div></body></html>"


@app.post("/heartbeat")
async def receive_heartbeat(stats: WorkerStats):
    active_workers[stats.worker_id] = {
        "stats": stats.model_dump(),
        "last_seen": datetime.now()
    }
    return {"status": "ok"}


@app.get("/assign_id")
async def assign_id():
    if pending_ids:
        assigned = pending_ids.popleft()
        print(f"📤 Worker picked up ID: {assigned}")
        return {"assigned_id": assigned}
    return {"assigned_id": None}


@app.post("/tasks")
async def create_task(task: Task):
    tasks_db[task.task_id] = task
    pending_ids.append(task.worker_id)
    print(f"📥 ID {task.worker_id} added to queue. Queue size: {len(pending_ids)}")
    return {"message": "Task created", "worker_id": task.worker_id}


@app.post("/stop/{worker_id}")
async def stop_worker(worker_id: str):
    stop_signals.add(str(worker_id))
    if worker_id in active_workers:
        del active_workers[worker_id]
    return {"message": f"Stop signal sent to {worker_id}"}


@app.get("/check_stop/{worker_id}")
async def check_stop(worker_id: str):
    if str(worker_id) in stop_signals:
        stop_signals.remove(str(worker_id))
        return {"should_stop": True}
    return {"should_stop": False}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("leader.app:app", host="127.0.0.1", port=8000, reload=True)


