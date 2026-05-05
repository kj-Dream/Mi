import asyncio
import logging
from agent_coordinator import AgentCoordinator
from config import settings

logging.basicConfig(level=settings.LOG_LEVEL, format=settings.LOG_FORMAT)
logger = logging.getLogger(__name__)

async def main():
    """主入口函数"""
    print("=" * 80)
    print("  多Agent协同自动化业务分析系统")
    print("=" * 80)
    
    # 初始化协调器
    coordinator = AgentCoordinator()
    
    # 示例用户请求
    sample_requests = [
        "分析本月华东区域电商业务的销售数据，包括销售额和增长率",
        "分析客户参与度和消费行为",
        "生成财务分析报告，包含营收、成本和利润"
    ]
    
    for i, request in enumerate(sample_requests, 1):
        print(f"\n{'=' * 80}")
        print(f" 请求 #{i}: {request}")
        print(f"{'=' * 80}")
        
        try:
            # 执行工作流
            result = await coordinator.execute_workflow(request)
            
            # 输出关键结果
            print(f"\n[意图识别] {result['intent']}")
            print(f"[置信度] {result['parser_result']['confidence']:.2f}")
            
            print(f"\n[数据采集] 从 {len(result['collector_result']['data_sources'])} 个数据源获取了 {result['collector_result']['record_count']} 条记录")
            
            print(f"\n[数据处理] 数据质量分数: {result['processor_result']['processing_summary']['data_quality_score']:.2f}")
            
            print(f"\n[分析推理] 推理步骤: {len(result['analyzer_result']['reasoning_steps'])} 步")
            print(f"[分析推理] 生成洞察: {len(result['analyzer_result']['insights'])} 个")
            print(f"[分析推理] 生成建议: {len(result['analyzer_result']['recommendations'])} 条")
            
            print(f"\n[报告生成] 已生成完整报告")
            print(f"\n[执行耗时] {result['workflow_duration']:.2f} 秒")
            
            # 打印报告摘要
            print(f"\n{'=' * 60}")
            print(" 报告摘要")
            print(f"{'=' * 60}")
            print(result['reporter_result']['executive_summary'])
            
        except Exception as e:
            logger.error(f"工作流执行失败: {str(e)}")
            print(f"❌ 执行失败: {str(e)}")
    
    # 打印系统状态
    print(f"\n{'=' * 80}")
    print(" 系统执行完成")
    print(f"{'=' * 80}")
    status = coordinator.get_agent_status_summary()
    print(f"Agent总数: {status['total_agents']}")
    print(f"成功执行: {status['active_agents']}")
    print(f"执行失败: {status['failed_agents']}")
    print(f"总错误数: {status['total_errors']}")

if __name__ == "__main__":
    asyncio.run(main())