# Distro_Task: Distributed Orchestration System

A professional-grade monitoring system built with **FastAPI** and **Python Asyncio**. This project demonstrates a high-level collaborative architecture between a web-based Leader and a multi-threaded Worker Manager that handles infinite background nodes from a single terminal session.

## 🚀 Key Features
- **Dynamic Orchestration**: Assign and manage worker IDs via a REST API.
- **Single-Terminal Manager**: Uses a custom loop to spawn asynchronous background tasks for each worker, eliminating manual tab management.
- **Live Monitor Dashboard**: A real-time HTML view showing memory (RAM) and CPU usage for every active node.
- **Graceful Lifecycle Management**: Support for remote termination of specific nodes directly from the API.

## 🛠️ Tech Stack
- **Backend**: FastAPI (Python)
- **Concurrency**: Asyncio & Httpx
- **Metrics**: Psutil
- **Data Integrity**: Pydantic (Strict Schema Validation)

## 📂 Project Structure
- `leader/app.py`: The central Leader. Manages the task queue, heartbeat registry, and the dashboard.
- `worker/agent.py`: The Manager. Polling the Leader for assignments and managing background node lifecycles.
- `schema.py`: Shared models for consistent data exchange between Leader and Worker.

## 📡 System Logic
1. **Assignment**: The Leader holds a queue of authorized IDs.
2. **Polling**: The Manager requests an ID. Once received, it spawns a background `asyncio` task.
3. **Heartbeat**: Each background node sends its system metrics every 2 seconds.
4. **Collaboration**: The Dashboard merges API registration data with live telemetry for a unified system view.
5. **Termination**: The API can trigger a shutdown signal, which the background node catches and uses to exit cleanly.