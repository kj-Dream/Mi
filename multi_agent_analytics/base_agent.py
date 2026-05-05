import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from config import settings

logger = logging.getLogger(__name__)
logging.basicConfig(level=settings.LOG_LEVEL, format=settings.LOG_FORMAT)

class BaseAgent(ABC):
    """所有Agent的基类，定义Agent的基本行为模式"""
    
    def __init__(self, agent_id: str, agent_name: str):
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.status = "idle"
        self.error_count = 0
    
    @abstractmethod
    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """执行Agent的核心任务"""
        pass
    
    async def run_with_retry(self, task: Dict[str, Any], max_retries: int = None) -> Dict[str, Any]:
        """带重试机制的执行方法"""
        attempts = max_retries or settings.MAX_RETRY_ATTEMPTS
        
        for attempt in range(attempts):
            try:
                self.status = "running"
                logger.info(f"Agent {self.agent_name} (ID: {self.agent_id}) executing task...")
                result = await self.execute(task)
                self.status = "completed"
                logger.info(f"Agent {self.agent_name} completed successfully")
                return result
            except Exception as e:
                self.error_count += 1
                logger.error(f"Agent {self.agent_name} failed (attempt {attempt + 1}/{attempts}): {str(e)}")
                if attempt < attempts - 1:
                    await asyncio.sleep(2 ** attempt)  # 指数退避
                else:
                    self.status = "failed"
                    raise
    
    def get_status(self) -> Dict[str, Any]:
        """获取Agent状态信息"""
        return {
            "agent_id": self.agent_id,
            "agent_name": self.agent_name,
            "status": self.status,
            "error_count": self.error_count
        }