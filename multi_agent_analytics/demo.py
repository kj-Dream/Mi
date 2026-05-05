import asyncio
import logging
from agent_coordinator import AgentCoordinator

logging.basicConfig(level=logging.INFO)

async def run_demo():
    """演示多Agent协同分析流程"""
    coordinator = AgentCoordinator()
    
    # 用户请求示例
    user_request = "分析本月电商业务的销售数据，重点关注华东和华南区域的销售额和增长率"
    
    print("📊 多Agent协同自动化业务分析系统演示")
    print("=" * 60)
    print(f"用户请求: {user_request}")
    print("-" * 60)
    
    # 执行工作流
    result = await coordinator.execute_workflow(user_request)
    
    # 展示完整报告内容
    print("\n📝 生成的分析报告:")
    print("-" * 60)
    print(result['reporter_result']['report_content'])
    
    # 展示可视化数据定义
    print("\n📈 可视化图表定义:")
    print("-" * 60)
    for viz in result['reporter_result']['visualizations']:
        print(f"\n图表类型: {viz['type']}")
        print(f"标题: {viz['title']}")
        print(f"数据: {viz['data']}")

if __name__ == "__main__":
    asyncio.run(run_demo())