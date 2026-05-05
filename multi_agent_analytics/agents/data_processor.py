import logging
from typing import Dict, Any, List
from base_agent import BaseAgent

logger = logging.getLogger(__name__)

class DataProcessorAgent(BaseAgent):
    """数据处理Agent - 负责数据清洗、转换和整合"""
    
    def __init__(self):
        super().__init__("processor-001", "DataProcessor")
    
    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """处理采集到的数据"""
        collected_data = task.get("collected_data", {})
        intent = task.get("intent", "")
        
        # 清洗各个数据源的数据
        cleaned_data = {}
        for source, data in collected_data.items():
            cleaned_data[source] = self._clean_data(source, data)
        
        # 根据意图整合数据
        integrated_data = self._integrate_data(cleaned_data, intent)
        
        # 生成数据质量报告
        quality_report = self._generate_quality_report(cleaned_data)
        
        logger.info(f"数据处理完成，整合记录数: {len(integrated_data.get('records', []))}")
        
        return {
            "cleaned_data": cleaned_data,
            "integrated_data": integrated_data,
            "quality_report": quality_report,
            "processing_summary": self._generate_summary(cleaned_data, integrated_data)
        }
    
    def _clean_data(self, source: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """清洗单个数据源的数据"""
        records = data.get("records", [])
        cleaned_records = []
        
        for record in records:
            cleaned = self._validate_and_clean_record(record, source)
            if cleaned:
                cleaned_records.append(cleaned)
        
        return {
            "records": cleaned_records,
            "metadata": data.get("metadata", {}),
            "cleaned_count": len(cleaned_records),
            "original_count": len(records)
        }
    
    def _validate_and_clean_record(self, record: Dict[str, Any], source: str) -> Dict[str, Any] | None:
        """验证并清洗单条记录"""
        # 移除空值字段
        cleaned = {k: v for k, v in record.items() if v is not None}
        
        # 数据类型转换
        numeric_fields = {"total_purchase", "quantity", "unit_price", "revenue", "cost", "profit", "stock"}
        for field in numeric_fields:
            if field in cleaned:
                try:
                    cleaned[field] = float(cleaned[field])
                except ValueError:
                    logger.warning(f"字段 {field} 无法转换为数值，记录已跳过")
                    return None
        
        # 日期格式标准化
        date_fields = {"last_purchase", "create_time", "date"}
        for field in date_fields:
            if field in cleaned:
                cleaned[field] = self._normalize_date(cleaned[field])
        
        return cleaned
    
    def _normalize_date(self, date_str: str) -> str:
        """标准化日期格式"""
        # 简单的日期格式处理
        if isinstance(date_str, str):
            return date_str[:10]  # 提取 YYYY-MM-DD
        return str(date_str)
    
    def _integrate_data(self, cleaned_data: Dict[str, Any], intent: str) -> Dict[str, Any]:
        """根据分析意图整合多个数据源"""
        integrated_records = []
        
        if intent in ["sales_analysis", "general_analysis"]:
            # 整合CRM和ERP数据
            crm_records = cleaned_data.get("crm", {}).get("records", [])
            erp_records = cleaned_data.get("erp", {}).get("records", [])
            
            for crm in crm_records[:10]:
                for erp in erp_records[:5]:
                    integrated_records.append({
                        "customer_id": crm.get("customer_id"),
                        "customer_name": crm.get("name"),
                        "region": crm.get("region"),
                        "order_id": erp.get("order_id"),
                        "product_id": erp.get("product_id"),
                        "total_amount": crm.get("total_purchase", 0) + erp.get("quantity", 0) * erp.get("unit_price", 0),
                        "purchase_count": crm.get("purchase_count", 0)
                    })
        
        elif intent == "customer_analysis":
            crm_records = cleaned_data.get("crm", {}).get("records", [])
            marketing_records = cleaned_data.get("marketing", {}).get("records", [])
            
            for crm in crm_records[:10]:
                integrated_records.append({
                    "customer_id": crm.get("customer_id"),
                    "name": crm.get("name"),
                    "region": crm.get("region"),
                    "total_purchase": crm.get("total_purchase", 0),
                    "engagement_score": self._calculate_engagement(crm, marketing_records)
                })
        
        return {
            "records": integrated_records,
            "integration_type": intent,
            "source_count": len(cleaned_data)
        }
    
    def _calculate_engagement(self, crm_record: Dict[str, Any], marketing_records: List[Dict[str, Any]]) -> float:
        """计算客户参与度分数"""
        base_score = crm_record.get("purchase_count", 0) * 10
        channel_factor = sum(m.get("clicks", 0) for m in marketing_records) / 100
        return min(base_score + channel_factor, 100)
    
    def _generate_quality_report(self, cleaned_data: Dict[str, Any]) -> Dict[str, Any]:
        """生成数据质量报告"""
        total_original = 0
        total_cleaned = 0
        
        for source, data in cleaned_data.items():
            total_original += data.get("original_count", 0)
            total_cleaned += data.get("cleaned_count", 0)
        
        return {
            "total_records_original": total_original,
            "total_records_cleaned": total_cleaned,
            "clean_rate": total_cleaned / total_original if total_original > 0 else 0,
            "sources_processed": len(cleaned_data)
        }
    
    def _generate_summary(self, cleaned_data: Dict[str, Any], integrated_data: Dict[str, Any]) -> Dict[str, Any]:
        """生成处理摘要"""
        return {
            "sources_cleaned": len(cleaned_data),
            "integrated_record_count": len(integrated_data.get("records", [])),
            "data_quality_score": self._calculate_quality_score(cleaned_data)
        }
    
    def _calculate_quality_score(self, cleaned_data: Dict[str, Any]) -> float:
        """计算数据质量分数"""
        scores = []
        for source, data in cleaned_data.items():
            original = data.get("original_count", 1)
            cleaned = data.get("cleaned_count", 0)
            scores.append(cleaned / original)
        return sum(scores) / len(scores) if scores else 0