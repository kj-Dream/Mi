import asyncio
import logging
from typing import Dict, Any, List
from base_agent import BaseAgent
from agents.request_parser import RequestParserAgent
from agents.data_collector import DataCollectorAgent
from agents.data_processor import DataProcessorAgent
from agents.analysis_engine import AnalysisEngineAgent
from agents.report_generator import ReportGeneratorAgent
from config import settings

logger = logging.getLogger(__name__)

class AgentCoordinator:
    """Agent协调器 - 负责管理多个Agent的协作流程"""
    
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self._register_agents()
        self.execution_history: List[Dict[str, Any]] = []
    
    def _register_agents(self):
        """注册所有Agent"""
        self.agents["request_parser"] = RequestParserAgent()
        self.agents["data_collector"] = DataCollectorAgent()
        self.agents["data_processor"] = DataProcessorAgent()
        self.agents["analysis_engine"] = AnalysisEngineAgent()
        self.agents["report_generator"] = ReportGeneratorAgent()
        
        logger.info(f"已注册 {len(self.agents)} 个Agent")
    
    async def execute_workflow(self, user_request: str) -> Dict[str, Any]:
        """执行完整的分析工作流"""
        workflow_start = asyncio.get_event_loop().time()
        
        logger.info(f"开始执行工作流，用户请求: {user_request}")
        
        # Step 1: 请求解析
        parser_result = await self._execute_agent("request_parser", {"user_request": user_request})
        intent = parser_result.get("intent")
        parameters = parser_result.get("parameters")
        
        # Step 2: 数据采集
        collector_result = await self._execute_agent("data_collector", {
            "intent": intent,
            "parameters": parameters
        })
        collected_data = collector_result.get("collected_data")
        
        # Step 3: 数据处理
        processor_result = await self._execute_agent("data_processor", {
            "collected_data": collected_data,
            "intent": intent
        })
        integrated_data = processor_result.get("integrated_data")
        
        # Step 4: 分析推理
        analyzer_result = await self._execute_agent("analysis_engine", {
            "integrated_data": integrated_data,
            "intent": intent,
            "parameters": parameters
        })
        insights = analyzer_result.get("insights")
        recommendations = analyzer_result.get("recommendations")
        reasoning_steps = analyzer_result.get("reasoning_steps")
        
        # Step 5: 报告生成
        reporter_result = await self._execute_agent("report_generator", {
            "insights": insights,
            "recommendations": recommendations,
            "reasoning_steps": reasoning_steps,
            "intent": intent,
            "parameters": parameters
        })
        
        workflow_end = asyncio.get_event_loop().time()
        duration = workflow_end - workflow_start
        
        # 记录执行历史
        self.execution_history.append({
            "timestamp": workflow_end,
            "user_request": user_request,
            "intent": intent,
            "duration": duration,
            "success": True
        })
        
        logger.info(f"工作流执行完成，耗时: {duration:.2f}秒")
        
        return {
            "user_request": user_request,
            "intent": intent,
            "parameters": parameters,
            "parser_result": parser_result,
            "collector_result": collector_result,
            "processor_result": processor_result,
            "analyzer_result": analyzer_result,
            "reporter_result": reporter_result,
            "workflow_duration": duration,
            "agent_status": self._get_all_agent_status()
        }
    
    async def _execute_agent(self, agent_key: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """执行单个Agent"""
        agent = self.agents.get(agent_key)
        if not agent:
            raise ValueError(f"Agent {agent_key} 未注册")
        
        try:
            result = await agent.run_with_retry(task)
            return result
        except Exception as e:
            logger.error(f"Agent {agent_key} 执行失败: {str(e)}")
            raise
    
    def _get_all_agent_status(self) -> Dict[str, Dict[str, Any]]:
        """获取所有Agent的状态"""
        status = {}
        for key, agent in self.agents.items():
            status[key] = agent.get_status()
        return status
    
    def get_workflow_history(self) -> List[Dict[str, Any]]:
        """获取工作流执行历史"""
        return self.execution_history
    
    def get_agent_status_summary(self) -> Dict[str, Any]:
        """获取Agent状态摘要"""
        summary = {
            "total_agents": len(self.agents),
            "active_agents": sum(1 for agent in self.agents.values() if agent.status == "completed"),
            "failed_agents": sum(1 for agent in self.agents.values() if agent.status == "failed"),
            "total_errors": sum(agent.error_count for agent in self.agents.values())
        }
        return summary