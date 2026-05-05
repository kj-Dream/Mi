# 多Agent协同自动化业务分析系统

## 项目概述

本系统是一个基于**多Agent协同 + 并发控制**的智能业务分析平台，通过多个专业Agent的协作和任务调度，实现从数据采集到报告生成的全流程自动化。

## 核心痛点解决

1. **数据孤岛问题**：企业数据分散在CRM、ERP、财务等多个系统中，人工整合效率低下
2. **分析复杂度高**：业务分析需要跨部门数据关联和深度推理，传统BI工具难以满足
3. **响应速度慢**：从数据查询到生成报告通常需要数天时间
4. **并发控制缺失**：多任务并行处理时缺乏优先级调度和负载均衡
5. **资源分配不均**：无法动态调整任务分配，导致部分Agent过载而其他闲置

## 核心架构

```
用户请求
    ↓
┌──────────────────────────────────────────────────────────────┐
│                    ConcurrentCoordinator                      │
│                  (并发协调器 - 核心调度中枢)                   │
└──────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  TaskQueue      │  │ PriorityScheduler│  │  LoadBalancer   │
│  (任务队列)      │  │  (优先级调度器)   │  │  (负载均衡器)    │
│  - 多优先级队列   │  │  - 抢占式调度    │  │  - Worker管理    │
│  - 任务状态追踪   │  │  - 饥饿预防      │  │  - 动态再平衡    │
│  - 重试机制      │  │  - 截止时间感知   │  │  - 性能监控      │
└─────────────────┘  └─────────────────┘  └─────────────────┘
    ↓
┌──────────────────────────────────────────────────────────────┐
│                      Agent Stage Workers                      │
├──────────┬──────────┬──────────┬──────────┬──────────────┤
│ Request  │  Data    │  Data    │ Analysis │   Report     │
│ Parser   │ Collector│ Processor│ Engine   │   Generator   │
│ Agent    │  Agent   │  Agent   │ Agent    │   Agent       │
└──────────┴──────────┴──────────┴──────────┴──────────────┘
```

## 核心功能模块

### 1. 任务队列管理 (TaskQueue)
- **多优先级队列**：支持 CRITICAL/HIGH/NORMAL/LOW 四个优先级
- **任务状态追踪**：PENDING → RUNNING → COMPLETED/FAILED/PREEMPTED
- **自动重试机制**：失败任务自动重试，最多3次
- **任务抢占**：高优先级任务可抢占低优先级任务

### 2. 优先级调度器 (PriorityScheduler)
- **多种调度策略**：
  - PRIORITY_ONLY：纯优先级调度
  - FAIR_SHARE：公平分享，防止饥饿
  - DEADLINE_AWARE：截止时间感知
  - LOAD_BALANCED：负载均衡调度
- **抢占式调度**：高优先级任务可中断低优先级任务
- **饥饿预防**：长时间等待的低优先级任务获得优先权

### 3. 负载均衡器 (LoadBalancer)
- **Worker管理**：注册/注销Worker，自动健康检查
- **智能分配**：基于负载、健康状态、平均耗时综合评分
- **动态再平衡**：检测到Worker过载时自动迁移任务
- **性能监控**：实时追踪CPU、内存使用情况

### 4. 并发协调器 (ConcurrentCoordinator)
- **工作流编排**：将复杂分析任务分解为多Stage执行
- **并行Stage执行**：支持多个Stage并行处理
- **统一调度**：整合任务队列、调度器、负载均衡器

## Agent组件

| Agent | 职责 | 并发能力 |
|-------|------|----------|
| RequestParser | 意图识别与参数提取 | 2个并发 |
| DataCollector | 多源数据采集 | 3个并发 |
| DataProcessor | 数据清洗与整合 | 2个并发 |
| AnalysisEngine | 深度分析与推理 | 2个并发 |
| ReportGenerator | 专业报告生成 | 2个并发 |

## 技术栈

- Python 3.10+
- asyncio（异步并发）
- pydantic（数据校验）
- heapq（优先级队列）

## 运行演示

```bash
python main.py          # 基础分析演示
python concurrent_demo.py  # 并发控制演示
```

## 项目文件结构

```
multi_agent_analytics/
├── config.py                 # 系统配置
├── base_agent.py             # Agent基类
├── task_queue.py             # 任务队列管理
├── priority_scheduler.py     # 优先级调度器
├── load_balancer.py          # 负载均衡器
├── concurrent_agent.py       # 并发Agent
├── concurrent_coordinator.py # 并发协调器
├── agent_coordinator.py      # Agent协调器
├── main.py                   # 主程序入口
├── concurrent_demo.py        # 并发演示
├── demo.py                   # 基础演示
└── agents/
    ├── request_parser.py     # 请求解析Agent
    ├── data_collector.py     # 数据采集Agent
    ├── data_processor.py     # 数据处理Agent
    ├── analysis_engine.py    # 分析推理Agent
    └── report_generator.py   # 报告生成Agent
```