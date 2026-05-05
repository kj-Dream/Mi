import asyncio
import logging
from collections import deque
from enum import IntEnum
from typing import Any, Dict, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

class TaskPriority(IntEnum):
    CRITICAL = 1
    HIGH = 2
    NORMAL = 3
    LOW = 4

class TaskStatus:
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PREEMPTED = "preempted"

@dataclass(order=True)
class Task:
    priority: int
    task_id: str = field(compare=False)
    task_type: str = field(compare=False)
    payload: Dict[str, Any] = field(compare=False)
    status: str = field(compare=False, default=TaskStatus.PENDING)
    created_at: datetime = field(compare=False, default_factory=datetime.now)
    started_at: Optional[datetime] = field(compare=False, default=None)
    completed_at: Optional[datetime] = field(compare=False, default=None)
    result: Any = field(compare=False, default=None)
    error: Optional[str] = field(compare=False, default=None)
    retry_count: int = field(compare=False, default=0)
    max_retries: int = field(compare=False, default=3)
    can_preempt: bool = field(compare=False, default=True)

    def __post_init__(self):
        if isinstance(self.priority, IntEnum):
            self.priority = int(self.priority)

class TaskQueue:
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self._queues: Dict[TaskPriority, deque] = {
            priority: deque() for priority in TaskPriority
        }
        self._running_tasks: Dict[str, Task] = {}
        self._completed_tasks: Dict[str, Task] = {}
        self._lock = asyncio.Lock()
        self._task_index: Dict[str, Task] = {}
        self._stats = {
            "total_submitted": 0,
            "total_completed": 0,
            "total_failed": 0,
            "total_preempted": 0
        }
    
    async def submit(self, task_type: str, payload: Dict[str, Any],
                    priority: TaskPriority = TaskPriority.NORMAL,
                    can_preempt: bool = True, max_retries: int = 3) -> str:
        async with self._lock:
            if self.size() >= self.max_size:
                raise QueueFullError(f"Task queue is full (max: {self.max_size})")
            
            task_id = str(uuid.uuid4())[:8]
            task = Task(
                priority=priority,
                task_id=task_id,
                task_type=task_type,
                payload=payload,
                can_preempt=can_preempt,
                max_retries=max_retries
            )
            
            self._queues[priority].append(task)
            self._task_index[task_id] = task
            self._stats["total_submitted"] += 1
            
            logger.info(f"Task submitted: {task_id} (type: {task_type}, priority: {priority.name})")
            return task_id
    
    async def get_next_task(self) -> Optional[Task]:
        async with self._lock:
            for priority in TaskPriority:
                if self._queues[priority]:
                    task = self._queues[priority].popleft()
                    task.status = TaskStatus.RUNNING
                    task.started_at = datetime.now()
                    self._running_tasks[task.task_id] = task
                    logger.info(f"Task {task.task_id} started (priority: {priority.name})")
                    return task
            return None
    
    async def complete_task(self, task_id: str, result: Any):
        async with self._lock:
            if task_id in self._running_tasks:
                task = self._running_tasks.pop(task_id)
                task.status = TaskStatus.COMPLETED
                task.completed_at = datetime.now()
                task.result = result
                self._completed_tasks[task_id] = task
                self._stats["total_completed"] += 1
                logger.info(f"Task {task_id} completed")
    
    async def fail_task(self, task_id: str, error: str):
        async with self._lock:
            if task_id in self._running_tasks:
                task = self._running_tasks.pop(task_id)
                task.retry_count += 1
                
                if task.retry_count < task.max_retries:
                    task.status = TaskStatus.PENDING
                    task.error = error
                    self._queues[TaskPriority(task.priority)].append(task)
                    logger.warning(f"Task {task_id} failed, retry {task.retry_count}/{task.max_retries}")
                else:
                    task.status = TaskStatus.FAILED
                    task.completed_at = datetime.now()
                    task.error = error
                    self._completed_tasks[task_id] = task
                    self._stats["total_failed"] += 1
                    logger.error(f"Task {task_id} failed permanently after {task.retry_count} retries")
    
    async def preempt_task(self, task_id: str, reason: str) -> Optional[Task]:
        async with self._lock:
            if task_id in self._running_tasks:
                task = self._running_tasks.pop(task_id)
                if task.can_preempt:
                    task.status = TaskStatus.PREEMPTED
                    task.completed_at = datetime.now()
                    task.error = reason
                    self._completed_tasks[task_id] = task
                    self._stats["total_preempted"] += 1
                    logger.warning(f"Task {task_id} preempted: {reason}")
                    return task
            return None
    
    async def cancel_task(self, task_id: str) -> bool:
        async with self._lock:
            if task_id in self._task_index:
                task = self._task_index.pop(task_id)
                if task.task_id in self._running_tasks:
                    self._running_tasks.pop(task.task_id)
                task.status = TaskStatus.CANCELLED
                self._completed_tasks[task.task_id] = task
                logger.info(f"Task {task_id} cancelled")
                return True
            return False
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        if task_id in self._task_index:
            task = self._task_index[task_id]
            return {
                "task_id": task.task_id,
                "task_type": task.task_type,
                "status": task.status,
                "priority": TaskPriority(task.priority).name,
                "created_at": task.created_at.isoformat(),
                "started_at": task.started_at.isoformat() if task.started_at else None,
                "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                "retry_count": task.retry_count
            }
        return None
    
    def get_running_tasks(self) -> list:
        return [t.task_id for t in self._running_tasks.values()]
    
    def size(self) -> int:
        return sum(len(q) for q in self._queues.values())
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            **self._stats,
            "pending_tasks": self.size(),
            "running_tasks": len(self._running_tasks),
            "completed_tasks": len(self._completed_tasks),
            "queue_by_priority": {
                priority.name: len(self._queues[priority])
                for priority in TaskPriority
            }
        }

class QueueFullError(Exception):
    pass