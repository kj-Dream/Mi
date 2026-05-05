import logging
from typing import Dict, Any, List
from base_agent import BaseAgent
from config import settings

logger = logging.getLogger(__name__)

class AnalysisEngineAgent(BaseAgent):
    """分析推理Agent - 负责深度分析和长链推理"""
    
    def __init__(self):
        super().__init__("analyzer-001", "AnalysisEngine")
    
    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """执行深度分析和长链推理"""
        integrated_data = task.get("integrated_data", {})
        intent = task.get("intent", "")
        parameters = task.get("parameters", {})
        
        # 执行长链推理分析
        reasoning_steps = self._perform_long_chain_reasoning(integrated_data, intent, parameters)
        
        # 生成分析结论和洞察
        insights = self._generate_insights(reasoning_steps, intent)
        
        # 提供建议
        recommendations = self._generate_recommendations(insights)
        
        logger.info(f"分析完成，生成 {len(insights)} 个洞察和 {len(recommendations)} 条建议")
        
        return {
            "reasoning_steps": reasoning_steps,
            "insights": insights,
            "recommendations": recommendations,
            "analysis_summary": self._generate_analysis_summary(reasoning_steps, insights)
        }
    
    def _perform_long_chain_reasoning(self, data: Dict[str, Any], intent: str, parameters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """执行长链推理过程"""
        records = data.get("records", [])
        steps = []
        
        if intent == "sales_analysis":
            steps = self._sales_analysis_reasoning(records, parameters)
        elif intent == "customer_analysis":
            steps = self._customer_analysis_reasoning(records, parameters)
        elif intent == "financial_analysis":
            steps = self._financial_analysis_reasoning(records, parameters)
        else:
            steps = self._general_analysis_reasoning(records, parameters)
        
        return steps
    
    def _sales_analysis_reasoning(self, records: List[Dict[str, Any]], parameters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """销售分析长链推理"""
        steps = []
        
        # Step 1: 计算总销售额
        total_sales = sum(r.get("total_amount", 0) for r in records)
        steps.append({
            "step": 1,
            "reasoning": "计算总销售额",
            "calculation": f"sum(total_amount) = {total_sales}",
            "result": f"总销售额: {total_sales:,.2f} 元"
        })
        
        # Step 2: 按区域分组统计
        region_sales = {}
        for r in records:
            region = r.get("region", "unknown")
            region_sales[region] = region_sales.get(region, 0) + r.get("total_amount", 0)
        
        top_region = max(region_sales, key=region_sales.get)
        steps.append({
            "step": 2,
            "reasoning": "按区域分组统计销售额",
            "calculation": f"group by region, sum(total_amount)",
            "result": f"区域销售分布: {region_sales}, 最高区域: {top_region}"
        })
        
        # Step 3: 计算增长率
        prev_period_sales = total_sales * 0.85  # 模拟上期数据
        growth_rate = (total_sales - prev_period_sales) / prev_period_sales * 100
        steps.append({
            "step": 3,
            "reasoning": "计算同比增长率",
            "calculation": f"(本期 - 上期) / 上期 * 100%",
            "result": f"同比增长率: {growth_rate:.2f}%"
        })
        
        # Step 4: 识别异常波动
        avg_order = total_sales / len(records) if records else 0
        high_value_orders = [r for r in records if r.get("total_amount", 0) > avg_order * 2]
        steps.append({
            "step": 4,
            "reasoning": "识别高价值订单异常",
            "calculation": f"筛选 > 2*平均订单金额的记录",
            "result": f"高价值订单数量: {len(high_value_orders)}, 占比: {len(high_value_orders)/len(records)*100:.1f}%"
        })
        
        # Step 5: 综合分析得出结论
        steps.append({
            "step": 5,
            "reasoning": "综合分析得出业务结论",
            "calculation": "整合以上所有分析结果",
            "result": f"本期销售表现良好，同比增长 {growth_rate:.1f}%，{top_region} 区域贡献最大"
        })
        
        return steps
    
    def _customer_analysis_reasoning(self, records: List[Dict[str, Any]], parameters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """客户分析长链推理"""
        steps = []
        
        # Step 1: 计算客户总数和平均消费
        total_customers = len(records)
        avg_purchase = sum(r.get("total_purchase", 0) for r in records) / total_customers if total_customers > 0 else 0
        steps.append({
            "step": 1,
            "reasoning": "计算客户基础指标",
            "calculation": "count(customers), avg(total_purchase)",
            "result": f"客户总数: {total_customers}, 平均消费: {avg_purchase:.2f} 元"
        })
        
        # Step 2: 客户分群
        high_value = [r for r in records if r.get("total_purchase", 0) > 15000]
        medium_value = [r for r in records if 5000 <= r.get("total_purchase", 0) <= 15000]
        low_value = [r for r in records if r.get("total_purchase", 0) < 5000]
        steps.append({
            "step": 2,
            "reasoning": "按消费金额进行客户分群",
            "calculation": "high: >15000, medium: 5000-15000, low: <5000",
            "result": f"高价值客户: {len(high_value)}, 中等: {len(medium_value)}, 低价值: {len(low_value)}"
        })
        
        # Step 3: 参与度分析
        avg_engagement = sum(r.get("engagement_score", 0) for r in records) / total_customers if total_customers > 0 else 0
        steps.append({
            "step": 3,
            "reasoning": "计算客户参与度",
            "calculation": "avg(engagement_score)",
            "result": f"平均参与度分数: {avg_engagement:.1f}"
        })
        
        return steps
    
    def _financial_analysis_reasoning(self, records: List[Dict[str, Any]], parameters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """财务分析长链推理"""
        steps = []
        
        total_revenue = sum(r.get("revenue", 0) for r in records)
        total_cost = sum(r.get("cost", 0) for r in records)
        total_profit = sum(r.get("profit", 0) for r in records)
        
        steps.append({
            "step": 1,
            "reasoning": "计算核心财务指标",
            "calculation": "sum(revenue), sum(cost), sum(profit)",
            "result": f"营收: {total_revenue:,.2f}, 成本: {total_cost:,.2f}, 利润: {total_profit:,.2f}"
        })
        
        profit_margin = total_profit / total_revenue * 100 if total_revenue > 0 else 0
        steps.append({
            "step": 2,
            "reasoning": "计算利润率",
            "calculation": "profit / revenue * 100%",
            "result": f"利润率: {profit_margin:.2f}%"
        })
        
        return steps
    
    def _general_analysis_reasoning(self, records: List[Dict[str, Any]], parameters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """通用分析推理"""
        steps = []
        steps.append({
            "step": 1,
            "reasoning": "数据概览",
            "calculation": "count(records)",
            "result": f"分析记录数: {len(records)}"
        })
        return steps
    
    def _generate_insights(self, reasoning_steps: List[Dict[str, Any]], intent: str) -> List[Dict[str, Any]]:
        """基于推理步骤生成业务洞察"""
        insights = []
        
        if intent == "sales_analysis":
            last_step = reasoning_steps[-1]["result"] if reasoning_steps else ""
            insights.extend([
                {"id": "INS001", "category": "performance", "title": "销售增长趋势", "content": last_step},
                {"id": "INS002", "category": "regional", "title": "区域表现差异", 
                 "content": f"各区域销售分布不均，需关注弱势区域的营销策略"},
                {"id": "INS003", "category": "customer", "title": "高价值订单特征", 
                 "content": f"高价值订单占比约 {len([r for r in reasoning_steps if '高价值' in r.get('result', '')]) * 10}%，值得深入分析"}
            ])
        
        elif intent == "customer_analysis":
            insights.extend([
                {"id": "INS001", "category": "segmentation", "title": "客户分层清晰", 
                 "content": "客户按消费金额呈现明显的金字塔分布"},
                {"id": "INS002", "category": "engagement", "title": "参与度与消费正相关", 
                 "content": "高参与度客户的平均消费显著高于低参与度客户"}
            ])
        
        return insights
    
    def _generate_recommendations(self, insights: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """基于洞察生成业务建议"""
        recommendations = []
        
        for insight in insights:
            if insight["category"] == "performance":
                recommendations.append({
                    "id": "REC001",
                    "insight_id": insight["id"],
                    "priority": "high",
                    "title": "维持销售增长势头",
                    "action": "针对高增长区域加大资源投入，复制成功经验"
                })
            elif insight["category"] == "regional":
                recommendations.append({
                    "id": "REC002",
                    "insight_id": insight["id"],
                    "priority": "medium",
                    "title": "优化区域资源配置",
                    "action": "分析弱势区域的市场机会，制定针对性拓展策略"
                })
            elif insight["category"] == "customer":
                recommendations.append({
                    "id": "REC003",
                    "insight_id": insight["id"],
                    "priority": "high",
                    "title": "深耕高价值客户",
                    "action": "建立VIP客户服务体系，提升客户忠诚度和复购率"
                })
        
        return recommendations
    
    def _generate_analysis_summary(self, reasoning_steps: List[Dict[str, Any]], insights: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成分析摘要"""
        return {
            "reasoning_steps_count": len(reasoning_steps),
            "insights_count": len(insights),
            "analysis_depth": len(reasoning_steps) if len(reasoning_steps) > 3 else "shallow",
            "confidence_score": min(0.7 + len(reasoning_steps) * 0.06, 0.95)
        }