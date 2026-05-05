import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import time

from task_queue import Task, TaskStatus

logger = logging.getLogger(__name__)

@dataclass
class WorkerMetrics:
    worker_id: str
    current_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    total_processing_time: float = 0.0
    avg_task_duration: float = 0.0
    last_heartbeat: datetime = field(default_factory=datetime.now)
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    is_healthy: bool = True
    is_overloaded: bool = False

class LoadBalancer:
    def __init__(self, max_tasks_per_worker: int = 3):
        self.max_tasks_per_worker = max_tasks_per_worker
        self._workers: Dict[str, WorkerMetrics] = {}
        self._task_assignments: Dict[str, str] = {}
        self._lock = asyncio.Lock()
        self._load_history: List[Dict[str, float]] = []

    async def register_worker(self, worker_id: str) -> bool:
        async with self._lock:
            if worker_id not in self._workers:
                self._workers[worker_id] = WorkerMetrics(worker_id=worker_id)
                logger.info(f"Worker {worker_id} registered")
                return True
            return False

    async def unregister_worker(self, worker_id: str) -> bool:
        async with self._lock:
            if worker_id in self._workers:
                del self._workers[worker_id]
                logger.info(f"Worker {worker_id} unregistered")
                return True
            return False

    async def update_worker_metrics(self, worker_id: str, metrics: Dict[str, Any]):
        async with self._lock:
            if worker_id in self._workers:
                worker = self._workers[worker_id]
                if "current_tasks" in metrics:
                    worker.current_tasks = metrics["current_tasks"]
                if "cpu_usage" in metrics:
                    worker.cpu_usage = metrics["cpu_usage"]
                if "memory_usage" in metrics:
                    worker.memory_usage = metrics["memory_usage"]
                worker.last_heartbeat = datetime.now()

                worker.is_overloaded = worker.cpu_usage > 80 or worker.memory_usage > 85
                worker.is_healthy = (datetime.now() - worker.last_heartbeat).seconds < 60

                logger.debug(f"Updated metrics for worker {worker_id}")

    async def assign_task(self, task: Task) -> Optional[str]:
        async with self._lock:
            available_workers = self._get_available_workers()

            if not available_workers:
                logger.warning("No available workers for task assignment")
                return None

            selected_worker = self._select_best_worker(available_workers)

            if selected_worker:
                self._workers[selected_worker].current_tasks += 1
                self._task_assignments[task.task_id] = selected_worker
                logger.info(f"Task {task.task_id} assigned to worker {selected_worker}")
                return selected_worker

            return None

    def _get_available_workers(self) -> List[str]:
        available = []
        for worker_id, metrics in self._workers.items():
            if (metrics.is_healthy and
                not metrics.is_overloaded and
                metrics.current_tasks < self.max_tasks_per_worker):
                available.append(worker_id)
        return available

    def _select_best_worker(self, available_workers: List[str]) -> Optional[str]:
        if not available_workers:
            return None

        scores = {}
        for worker_id in available_workers:
            metrics = self._workers[worker_id]

            load_factor = metrics.current_tasks / self.max_tasks_per_worker
            health_factor = 1.0 if metrics.is_healthy else 0.0
            overload_factor = 0.5 if metrics.is_overloaded else 1.0
            efficiency_factor = 1.0 / (metrics.avg_task_duration + 1)

            score = (
                (1 - load_factor) * 0.4 +
                health_factor * 0.2 +
                overload_factor * 0.2 +
                efficiency_factor * 0.2
            )
            scores[worker_id] = score

        return max(scores, key=scores.get)

    async def complete_task(self, task_id: str, duration: float):
        async with self._lock:
            if task_id in self._task_assignments:
                worker_id = self._task_assignments.pop(task_id)
                if worker_id in self._workers:
                    worker = self._workers[worker_id]
                    worker.current_tasks -= 1
                    worker.completed_tasks += 1
                    worker.total_processing_time += duration
                    worker.avg_task_duration = (
                        worker.total_processing_time / worker.completed_tasks
                    )
                    logger.info(f"Task {task_id} completed on worker {worker_id}")

    async def fail_task(self, task_id: str):
        async with self._lock:
            if task_id in self._task_assignments:
                worker_id = self._task_assignments.pop(task_id)
                if worker_id in self._workers:
                    worker = self._workers[worker_id]
                    worker.current_tasks -= 1
                    worker.failed_tasks += 1
                    logger.warning(f"Task {task_id} failed on worker {worker_id}")

    def get_worker_load(self, worker_id: str) -> Optional[Dict[str, Any]]:
        if worker_id in self._workers:
            metrics = self._workers[worker_id]
            return {
                "worker_id": worker_id,
                "current_tasks": metrics.current_tasks,
                "max_tasks": self.max_tasks_per_worker,
                "load_percentage": (metrics.current_tasks / self.max_tasks_per_worker) * 100,
                "completed_tasks": metrics.completed_tasks,
                "failed_tasks": metrics.failed_tasks,
                "avg_task_duration": metrics.avg_task_duration,
                "cpu_usage": metrics.cpu_usage,
                "memory_usage": metrics.memory_usage,
                "is_healthy": metrics.is_healthy,
                "is_overloaded": metrics.is_overloaded
            }
        return None

    def get_all_workers_load(self) -> List[Dict[str, Any]]:
        return [
            self.get_worker_load(worker_id)
            for worker_id in self._workers.keys()
        ]

    def get_system_load(self) -> Dict[str, Any]:
        if not self._workers:
            return {
                "total_workers": 0,
                "active_workers": 0,
                "avg_load": 0.0,
                "total_tasks": 0,
                "overloaded_workers": 0
            }

        total_load = sum(
            w.current_tasks / self.max_tasks_per_worker
            for w in self._workers.values()
        )
        active = sum(1 for w in self._workers.values() if w.current_tasks > 0)
        overloaded = sum(1 for w in self._workers.values() if w.is_overloaded)

        return {
            "total_workers": len(self._workers),
            "active_workers": active,
            "avg_load": total_load / len(self._workers),
            "total_tasks": sum(w.current_tasks for w in self._workers.values()),
            "overloaded_workers": overloaded,
            "worker_loads": self.get_all_workers_load()
        }

    async def rebalance(self) -> Dict[str, str]:
        rebalance_plan = {}

        async with self._lock:
            overloaded_workers = [
                w for w in self._workers.values()
                if w.is_overloaded or w.current_tasks > self.max_tasks_per_worker
            ]

            underutilized_workers = [
                w for w in self._workers.values()
                if w.current_tasks < self.max_tasks_per_worker - 1 and not w.is_overloaded
            ]

            for overloaded in overloaded_workers:
                if not underutilized_workers:
                    break

                tasks_to_move = overloaded.current_tasks - self.max_tasks_per_worker
                for _ in range(tasks_to_move):
                    if not underutilized_workers:
                        break
                    target = underutilized_workers.pop(0)
                    rebalance_plan[overloaded.worker_id] = target.worker_id
                    overloaded.current_tasks -= 1
                    target.current_tasks += 1

        if rebalance_plan:
            logger.info(f"Rebalance plan: {rebalance_plan}")

        return rebalance_plan