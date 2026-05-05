import os
from pydantic import BaseSettings

class Settings(BaseSettings):
    # 系统配置
    SYSTEM_NAME: str = "Multi-Agent Analytics Platform"
    SYSTEM_VERSION: str = "1.0.0"
    
    # Agent配置
    AGENT_TIMEOUT: int = 300
    MAX_RETRY_ATTEMPTS: int = 3
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # 数据存储
    DATA_DIR: str = "./data"
    CACHE_DIR: str = "./cache"
    
    # 推理配置
    MAX_INFERENCE_STEPS: int = 50
    ENABLE_LONG_CHAIN_REASONING: bool = True

settings = Settings()

# 确保目录存在
os.makedirs(settings.DATA_DIR, exist_ok=True)
os.makedirs(settings.CACHE_DIR, exist_ok=True)