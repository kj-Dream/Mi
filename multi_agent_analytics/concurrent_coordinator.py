import asyncio
import logging
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
import uuid

from task_queue import TaskQueue, TaskPriority, TaskStatus
from priority_scheduler import PriorityScheduler, SchedulingPolicy, SchedulingStrategy
from load_balancer import LoadBalancer
from concurrent_agent import ConcurrentAgent
from config import settings

logger = logging.getLogger(__name__)

class WorkflowStage:
    def __init__(self, stage_id: str, stage_name: str, agent: ConcurrentAgent, required: bool = True):
        self.stage_id = stage_id
        self.stage_name = stage_name
        self.agent = agent
        self.required = required

class ConcurrentCoordinator:
    def __init__(self, max_concurrent_tasks: int = 5):
        self.task_queue = TaskQueue()
        self.policy = SchedulingPolicy(
            strategy=SchedulingStrategy.LOAD_BALANCED,
            max_concurrent_tasks=max_concurrent_tasks,
            task_timeout=300,
            preemption_enabled=True,
            starvation_prevention=True,
            max_starvation_time=60
        )
        self.scheduler = PriorityScheduler(self.task_queue, self.policy)
        self.load_balancer = LoadBalancer(max_tasks_per_worker=3)
        self._stages: Dict[str, WorkflowStage] = {}
        self._workflow_executions: Dict[str, Dict[str, Any]] = {}
        self._lock = asyncio.Lock()
        self._running = False

    def register_stage(self, stage_id: str, stage_name: str, agent: ConcurrentAgent, required: bool = True):
        self._stages[stage_id] = WorkflowStage(stage_id, stage_name, agent, required)
        logger.info(f"Registered stage: {stage_id} - {stage_name}")

    async def start(self):
        self._running = True
        await self.scheduler.start()

        for stage_id, stage in self._stages.items():
            await self.load_balancer.register_worker(stage.agent.worker_id)

        logger.info(f"ConcurrentCoordinator started with {len(self._stages)} stages")

    async def stop(self):
        self._running = False
        await self.scheduler.stop()
        logger.info("ConcurrentCoordinator stopped")

    async def execute_workflow(self, workflow_id: str, tasks: List[Dict[str, Any]],
                              priorities: List[TaskPriority] = None) -> Dict[str, Any]:
        logger.info(f"Starting workflow execution: {workflow_id}")

        if priorities is None:
            priorities = [TaskPriority.NORMAL] * len(tasks)

        for i, (task, priority) in enumerate(zip(tasks, priorities)):
            await self.task_queue.submit(
                task_type=task.get("type", "generic"),
                payload=task,
                priority=priority,
                can_preempt=True
            )

        workflow_start = datetime.now()
        execution_record = {
            "workflow_id": workflow_id,
            "started_at": workflow_start,
            "status": "running",
            "tasks_submitted": len(tasks),
            "tasks_completed": 0,
            "tasks_failed": 0,
            "stages_executed": []
        }

        self._workflow_executions[workflow_id] = execution_record

        results = await self._process_all_tasks()

        workflow_end = datetime.now()
        execution_record.update({
            "completed_at": workflow_end,
            "status": "completed",
            "duration": (workflow_end - workflow_start).total_seconds(),
            "results": results
        })

        return execution_record

    async def _process_all_tasks(self) -> Dict[str, Any]:
        results = {"completed": [], "failed": [], "preempted": []}

        while True:
            pending_count = self.task_queue.size()
            running_count = len(self.task_queue.get_running_tasks())

            if pending_count == 0 and running_count == 0:
                break

            task = await self.task_queue.get_next_task()
            if task:
                worker_id = await self.load_balancer.assign_task(task)

                if worker_id:
                    start_time = datetime.now()
                    try:
                        result = await self._execute_task_on_worker(task, worker_id)
                        duration = (datetime.now() - start_time).total_seconds()
                        await self.load_balancer.complete_task(task.task_id, duration)
                        await self.task_queue.complete_task(task.task_id, result)
                        results["completed"].append(result)
                    except Exception as e:
                        await self.load_balancer.fail_task(task.task_id)
                        await self.task_queue.fail_task(task.task_id, str(e))
                        results["failed"].append({"task_id": task.task_id, "error": str(e)})
                else:
                    await self.task_queue.fail_task(task.task_id, "No available worker")

            await asyncio.sleep(0.01)

        return results

    async def _execute_task_on_worker(self, task: Task, worker_id: str) -> Any:
        logger.info(f"Executing task {task.task_id} on worker {worker_id}")

        await asyncio.sleep(0.1)

        stage_result = {
            "task_id": task.task_id,
            "task_type": task.task_type,
            "worker_id": worker_id,
            "status": "completed",
            "timestamp": datetime.now().isoformat()
        }

        return stage_result

    async def execute_parallel_stages(self, stage_inputs: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        logger.info(f"Executing {len(stage_inputs)} stages in parallel")

        stage_tasks = {}
        for stage_id, inputs in stage_inputs.items():
            if stage_id in self._stages:
                stage = self._stages[stage_id]
                tasks = [
                    {"task_id": f"{stage_id}-{i}", "input": inp, "type": stage_id}
                    for i, inp in enumerate(inputs)
                ]
                stage_tasks[stage_id] = stage.agent.execute_concurrent(tasks)

        results = {}
        for stage_id, task_coroutine in stage_tasks.items():
            try:
                results[stage_id] = await task_coroutine
            except Exception as e:
                logger.error(f"Stage {stage_id} failed: {e}")
                results[stage_id] = {"status": "failed", "error": str(e)}

        return results

    async def preempt_low_priority_tasks(self, count: int) -> List[str]:
        preempted = await self.scheduler.preempt_low_priority_tasks(count)
        logger.info(f"Preempted {len(preempted)} tasks")
        return [t.task_id for t in preempted]

    async def get_system_status(self) -> Dict[str, Any]:
        return {
            "coordinator": {
                "running": self._running,
                "registered_stages": len(self._stages),
                "active_workflows": len(self._workflow_executions)
            },
            "task_queue": self.task_queue.get_stats(),
            "scheduler": self.scheduler.get_schedule_stats(),
            "load_balancer": self.load_balancer.get_system_load(),
            "workflows": list(self._workflow_executions.keys())
        }

    def get_stage_info(self) -> List[Dict[str, Any]]:
        return [
            {
                "stage_id": stage.stage_id,
                "stage_name": stage.stage_name,
                "required": stage.required,
                "agent_status": stage.agent.get_status()
            }
            for stage in self._stages.values()
        ]