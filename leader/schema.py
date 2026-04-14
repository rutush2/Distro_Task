from pydantic import BaseModel
from typing import Optional, Dict
from enum import Enum


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Task(BaseModel):
    task_id: str
    data: Dict
    status: str = "pending"
    worker_id: Optional[str] = None
    result: Optional[Dict]  = None

class WorkerStats(BaseModel):
    worker_id: str
    cpu_usage: float
    ram_usage: float
    available_slots: int