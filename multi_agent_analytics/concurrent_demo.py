import asyncio
import logging
from datetime import datetime

from concurrent_coordinator import ConcurrentCoordinator
from concurrent_agent import ConcurrentAgent
from task_queue import TaskPriority
from config import settings

logging.basicConfig(level=settings.LOG_LEVEL, format=settings.LOG_FORMAT)
logger = logging.getLogger(__name__)

async def demo_concurrent_execution():
    print("=" * 70)
    print("  多Agent并发控制与任务调度系统演示")
    print("=" * 70)

    coordinator = ConcurrentCoordinator(max_concurrent_tasks=5)

    coordinator.register_stage("parser", "Request Parser Agent",
                              ConcurrentAgent("parser", "RequestParser", max_concurrent=2))
    coordinator.register_stage("collector", "Data Collector Agent",
                              ConcurrentAgent("collector", "DataCollector", max_concurrent=3))
    coordinator.register_stage("processor", "Data Processor Agent",
                              ConcurrentAgent("processor", "DataProcessor", max_concurrent=2))
    coordinator.register_stage("analyzer", "Analysis Engine Agent",
                              ConcurrentAgent("analyzer", "AnalysisEngine", max_concurrent=2))
    coordinator.register_stage("reporter", "Report Generator Agent",
                              ConcurrentAgent("reporter", "ReportGenerator", max_concurrent=2))

    await coordinator.start()

    print("\n📊 系统状态:")
    status = await coordinator.get_system_status()
    print(f"  - 注册Stage数: {status['coordinator']['registered_stages']}")
    print(f"  - 任务队列最大容量: {status['task_queue']['pending_tasks']}")
    print(f"  - 调度策略: {status['scheduler']['strategy']}")
    print(f"  - 最大并发任务数: {status['scheduler']['policy']['max_concurrent_tasks']}")
    print(f"  - 抢占式调度: {'启用' if status['scheduler']['policy']['preemption_enabled'] else '禁用'}")

    print("\n" + "-" * 70)
    print(" 场景1: 多任务并行提交")
    print("-" * 70)

    tasks = [
        {"type": "sales_analysis", "request": "分析本月销售额", "region": "华东"},
        {"type": "customer_analysis", "request": "客户分层分析", "region": "华南"},
        {"type": "inventory_analysis", "request": "库存预警", "region": "华北"},
        {"type": "financial_analysis", "request": "利润分析", "region": "全国"},
        {"type": "market_analysis", "request": "市场趋势", "region": "全国"},
    ]
    priorities = [
        TaskPriority.HIGH,
        TaskPriority.NORMAL,
        TaskPriority.CRITICAL,
        TaskPriority.NORMAL,
        TaskPriority.LOW
    ]

    print(f"\n  提交 {len(tasks)} 个任务，优先级分配:")
    for i, (task, priority) in enumerate(zip(tasks, priorities)):
        print(f"    任务{i+1}: {task['type']} - 优先级: {priority.name}")

    result1 = await coordinator.execute_workflow(
        workflow_id="workflow-001",
        tasks=tasks,
        priorities=priorities
    )

    print(f"\n  ✅ 工作流执行完成:")
    print(f"     任务提交数: {result1['tasks_submitted']}")
    print(f"     任务完成数: {result1['tasks_completed']}")
    print(f"     任务失败数: {result1['tasks_failed']}")
    print(f"     执行时长: {result1['duration']:.3f}秒")

    print("\n" + "-" * 70)
    print(" 场景2: 多Stage并行执行")
    print("-" * 70)

    stage_inputs = {
        "parser": [
            {"request": "销售分析", "priority": "high"},
            {"request": "客户分析", "priority": "normal"}
        ],
        "collector": [
            {"source": "crm", "params": {}},
            {"source": "erp", "params": {}},
            {"source": "finance", "params": {}}
        ],
        "processor": [
            {"operation": "clean", "target": "crm"},
            {"operation": "integrate", "target": "all"}
        ]
    }

    print(f"\n  并行执行 {len(stage_inputs)} 个Stage:")
    for stage_id, inputs in stage_inputs.items():
        print(f"    - {stage_id}: {len(inputs)} 个子任务")

    result2 = await coordinator.execute_parallel_stages(stage_inputs)

    print(f"\n  ✅ Stage执行结果:")
    for stage_id, stage_result in result2.items():
        status_str = "成功" if stage_result.get("status") != "failed" else "失败"
        total = stage_result.get("total_tasks", 0)
        completed = stage_result.get("completed", 0)
        print(f"    - {stage_id}: {status_str} ({completed}/{total})")

    print("\n" + "-" * 70)
    print(" 场景3: 系统负载均衡状态")
    print("-" * 70)

    load_status = coordinator.load_balancer.get_system_load()
    print(f"\n  Worker负载状态:")
    print(f"    总Worker数: {load_status['total_workers']}")
    print(f"    活跃Worker数: {load_status['active_workers']}")
    print(f"    平均负载: {load_status['avg_load']*100:.1f}%")
    print(f"    总任务数: {load_status['total_tasks']}")
    print(f"    过载Worker数: {load_status['overloaded_workers']}")

    for worker_load in load_status.get("worker_loads", []):
        if worker_load:
            print(f"\n    Worker: {worker_load['worker_id']}")
            print(f"      当前任务: {worker_load['current_tasks']}/{worker_load['max_tasks']}")
            print(f"      负载率: {worker_load['load_percentage']:.1f}%")
            print(f"      完成任务: {worker_load['completed_tasks']}")
            print(f"      平均耗时: {worker_load['avg_task_duration']:.3f}秒")
            print(f"      健康状态: {'正常' if worker_load['is_healthy'] else '异常'}")
            print(f"      过载状态: {'是' if worker_load['is_overloaded'] else '否'}")

    print("\n" + "-" * 70)
    print(" 场景4: 任务队列状态")
    print("-" * 70)

    queue_stats = coordinator.task_queue.get_stats()
    print(f"\n  队列统计:")
    print(f"    总提交任务: {queue_stats['total_submitted']}")
    print(f"    总完成任务: {queue_stats['total_completed']}")
    print(f"    总失败任务: {queue_stats['total_failed']}")
    print(f"    总抢占任务: {queue_stats['total_preempted']}")
    print(f"\n  按优先级排队:")
    for priority, count in queue_stats["queue_by_priority"].items():
        print(f"    {priority}: {count}")

    await coordinator.stop()

    print("\n" + "=" * 70)
    print("  并发控制演示完成")
    print("=" * 70)

    return coordinator

if __name__ == "__main__":
    asyncio.run(demo_concurrent_execution())