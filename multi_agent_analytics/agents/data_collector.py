import asyncio
import logging
from typing import Dict, Any, List
from base_agent import BaseAgent
from config import settings

logger = logging.getLogger(__name__)

class DataCollectorAgent(BaseAgent):
    """数据采集Agent - 负责从多个数据源采集数据"""
    
    def __init__(self):
        super().__init__("collector-001", "DataCollector")
        self.data_sources = ["crm", "erp", "finance", "warehouse", "marketing"]
    
    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """从多个数据源并行采集数据"""
        intent = task.get("intent", "")
        parameters = task.get("parameters", {})
        
        # 确定需要访问的数据源
        required_sources = self._determine_sources(intent)
        
        # 并行采集数据
        tasks = [self._fetch_from_source(source, parameters) for source in required_sources]
        results = await asyncio.gather(*tasks)
        
        # 整合数据
        collected_data = {}
        for source, data in zip(required_sources, results):
            collected_data[source] = data
        
        logger.info(f"成功从 {len(required_sources)} 个数据源采集数据")
        
        return {
            "data_sources": required_sources,
            "collected_data": collected_data,
            "record_count": sum(len(data.get("records", [])) for data in collected_data.values())
        }
    
    def _determine_sources(self, intent: str) -> List[str]:
        """根据分析意图确定需要访问的数据源"""
        source_mapping = {
            "sales_analysis": ["crm", "erp", "finance"],
            "customer_analysis": ["crm", "marketing"],
            "inventory_analysis": ["warehouse", "erp"],
            "financial_analysis": ["finance", "erp"],
            "market_analysis": ["marketing", "crm"],
            "general_analysis": ["crm", "erp", "finance"]
        }
        return source_mapping.get(intent, ["crm", "erp"])
    
    async def _fetch_from_source(self, source: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """从单个数据源获取数据"""
        logger.debug(f"正在从 {source} 数据源获取数据")
        
        # 模拟API调用延迟
        await asyncio.sleep(0.5)
        
        # 根据数据源类型生成模拟数据
        if source == "crm":
            return self._generate_crm_data(parameters)
        elif source == "erp":
            return self._generate_erp_data(parameters)
        elif source == "finance":
            return self._generate_finance_data(parameters)
        elif source == "warehouse":
            return self._generate_warehouse_data(parameters)
        elif source == "marketing":
            return self._generate_marketing_data(parameters)
        
        return {"records": [], "metadata": {"source": source}}
    
    def _generate_crm_data(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """生成模拟CRM数据"""
        return {
            "records": [
                {"customer_id": f"C{1000+i}", "name": f"客户{i}", "region": parameters["regions"][0], 
                 "total_purchase": 10000 + i * 500, "purchase_count": 5 + i, "last_purchase": "2024-01-15"}
                for i in range(20)
            ],
            "metadata": {"source": "crm", "time_range": parameters.get("time_range", "month")}
        }
    
    def _generate_erp_data(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """生成模拟ERP数据"""
        return {
            "records": [
                {"order_id": f"ORD{2000+i}", "product_id": f"P{100+i}", "quantity": 10 + i, 
                 "unit_price": 500 + i * 10, "status": "completed", "create_time": "2024-01-10"}
                for i in range(30)
            ],
            "metadata": {"source": "erp", "time_range": parameters.get("time_range", "month")}
        }
    
    def _generate_finance_data(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """生成模拟财务数据"""
        return {
            "records": [
                {"date": f"2024-01-{str(i).zfill(2)}", "revenue": 50000 + i * 2000, 
                 "cost": 30000 + i * 1000, "profit": 20000 + i * 1000}
                for i in range(1, 16)
            ],
            "metadata": {"source": "finance", "time_range": parameters.get("time_range", "month")}
        }
    
    def _generate_warehouse_data(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """生成模拟仓库数据"""
        return {
            "records": [
                {"product_id": f"P{100+i}", "stock": 100 - i * 3, "min_stock": 20, 
                 "max_stock": 200, "warehouse": "WH001"}
                for i in range(20)
            ],
            "metadata": {"source": "warehouse", "time_range": parameters.get("time_range", "month")}
        }
    
    def _generate_marketing_data(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """生成模拟营销数据"""
        return {
            "records": [
                {"campaign_id": f"CAM{500+i}", "channel": ["wechat", "weibo", "douyin"][i % 3], 
                 "impressions": 10000 + i * 500, "clicks": 500 + i * 20, "conversions": 20 + i}
                for i in range(15)
            ],
            "metadata": {"source": "marketing", "time_range": parameters.get("time_range", "month")}
        }