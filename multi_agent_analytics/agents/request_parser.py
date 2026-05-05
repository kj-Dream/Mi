import logging
from typing import Dict, Any, List
from base_agent import BaseAgent

logger = logging.getLogger(__name__)

class RequestParserAgent(BaseAgent):
    """请求解析Agent - 负责理解用户意图并提取关键参数"""
    
    def __init__(self):
        super().__init__("parser-001", "RequestParser")
    
    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """解析用户请求，识别意图和参数"""
        user_request = task.get("user_request", "")
        
        # NLP语义解析：识别分析类型、时间范围、业务维度等
        intent = self._identify_intent(user_request)
        parameters = self._extract_parameters(user_request)
        
        logger.info(f"识别意图: {intent}, 提取参数: {parameters}")
        
        return {
            "intent": intent,
            "parameters": parameters,
            "original_request": user_request,
            "confidence": self._calculate_confidence(intent, parameters)
        }
    
    def _identify_intent(self, request: str) -> str:
        """识别用户请求意图"""
        request_lower = request.lower()
        
        intent_keywords = {
            "sales_analysis": ["销售", "营收", "订单", "收入"],
            "customer_analysis": ["客户", "用户", "会员", "留存"],
            "inventory_analysis": ["库存", "库存管理", "库存预警"],
            "financial_analysis": ["财务", "成本", "利润", "预算"],
            "market_analysis": ["市场", "竞品", "趋势"]
        }
        
        for intent, keywords in intent_keywords.items():
            if any(keyword in request_lower for keyword in keywords):
                return intent
        
        return "general_analysis"
    
    def _extract_parameters(self, request: str) -> Dict[str, Any]:
        """从请求中提取关键参数"""
        params = {
            "time_range": self._parse_time_range(request),
            "business_units": self._parse_business_units(request),
            "regions": self._parse_regions(request),
            "metrics": self._parse_metrics(request)
        }
        return params
    
    def _parse_time_range(self, request: str) -> str:
        """解析时间范围"""
        time_keywords = {
            "本周": "this_week",
            "本月": "this_month",
            "本季度": "this_quarter",
            "本年": "this_year",
            "上周": "last_week",
            "上月": "last_month",
            "上季度": "last_quarter",
            "去年": "last_year",
            "同比": "year_over_year",
            "环比": "month_over_month"
        }
        
        for keyword, value in time_keywords.items():
            if keyword in request:
                return value
        return "custom"
    
    def _parse_business_units(self, request: str) -> List[str]:
        """解析业务单元"""
        units = []
        unit_keywords = {"电商": "ecommerce", "零售": "retail", "批发": "wholesale", "线上": "online", "线下": "offline"}
        for keyword, value in unit_keywords.items():
            if keyword in request:
                units.append(value)
        return units if units else ["all"]
    
    def _parse_regions(self, request: str) -> List[str]:
        """解析地域范围"""
        regions = []
        region_keywords = {"华北": "north", "华东": "east", "华南": "south", "西南": "west", "全国": "national"}
        for keyword, value in region_keywords.items():
            if keyword in request:
                regions.append(value)
        return regions if regions else ["national"]
    
    def _parse_metrics(self, request: str) -> List[str]:
        """解析关注指标"""
        metrics = []
        metric_keywords = {"销售额": "sales", "利润": "profit", "增长率": "growth_rate", "转化率": "conversion_rate"}
        for keyword, value in metric_keywords.items():
            if keyword in request:
                metrics.append(value)
        return metrics if metrics else ["sales", "profit"]
    
    def _calculate_confidence(self, intent: str, parameters: Dict[str, Any]) -> float:
        """计算解析置信度"""
        score = 0.7  # 基础分
        if parameters["time_range"] != "custom":
            score += 0.1
        if len(parameters["business_units"]) > 1:
            score += 0.05
        if len(parameters["regions"]) > 1:
            score += 0.05
        if len(parameters["metrics"]) > 1:
            score += 0.1
        return min(score, 1.0)