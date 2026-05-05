import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime

from task_queue import Task, TaskPriority, TaskStatus
from load_balancer import LoadBalancer

logger = logging.getLogger(__name__)

class ConcurrentAgent:
    def __init__(self, agent_id: str, agent_name: str, max_concurrent: int = 3):
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.max_concurrent = max_concurrent
        self._active_tasks: Dict[str, asyncio.Task] = {}
        self._task_results: Dict[str, Any] = {}
        self._lock = asyncio.Lock()
        self._worker_id = f"worker-{agent_id}"

    async def execute_concurrent(self, tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        logger.info(f"{self.agent_name} starting {len(tasks)} concurrent tasks")

        async with self._lock:
            if len(tasks) > self.max_concurrent:
                logger.warning(f"Task count {len(tasks)} exceeds max {self.max_concurrent}, will be queued")

        task_futures = []
        for i, task in enumerate(tasks):
            task_id = f"{self.agent_id}-task-{i}"
            future = asyncio.create_task(self._execute_single(task, task_id))
            self._active_tasks[task_id] = future

        results = await asyncio.gather(*task_futures, return_exceptions=True)

        for task_id, result in zip([t["task_id"] for t in tasks], results):
            if isinstance(result, Exception):
                self._task_results[task_id] = {"status": "failed", "error": str(result)}
            else:
                self._task_results[task_id] = result

        return {
            "agent_id": self.agent_id,
            "agent_name": self.agent_name,
            "total_tasks": len(tasks),
            "completed": sum(1 for r in self._task_results.values() if r.get("status") != "failed"),
            "results": self._task_results
        }

    async def _execute_single(self, task: Dict[str, Any], task_id: str) -> Any:
        try:
            await asyncio.sleep(0.1)
            return {"task_id": task_id, "status": "completed", "result": task}
        except Exception as e:
            logger.error(f"Task {task_id} failed: {e}")
            raise

    def get_status(self) -> Dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "agent_name": self.agent_name,
            "active_tasks": len(self._active_tasks),
            "max_concurrent": self.max_concurrent,
            "completed_tasks": len(self._task_results)
        }