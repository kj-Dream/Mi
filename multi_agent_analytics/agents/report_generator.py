import logging
from typing import Dict, Any, List
from base_agent import BaseAgent

logger = logging.getLogger(__name__)

class ReportGeneratorAgent(BaseAgent):
    """报告生成Agent - 负责生成专业格式的分析报告"""
    
    def __init__(self):
        super().__init__("reporter-001", "ReportGenerator")
    
    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """生成分析报告"""
        insights = task.get("insights", [])
        recommendations = task.get("recommendations", [])
        reasoning_steps = task.get("reasoning_steps", [])
        intent = task.get("intent", "")
        parameters = task.get("parameters", {})
        
        # 生成报告主体
        report_content = self._generate_report_content(insights, recommendations, reasoning_steps, intent, parameters)
        
        # 生成报告摘要
        executive_summary = self._generate_executive_summary(insights, recommendations)
        
        # 生成可视化数据
        visualizations = self._generate_visualizations(insights, parameters)
        
        logger.info("报告生成完成")
        
        return {
            "report_content": report_content,
            "executive_summary": executive_summary,
            "visualizations": visualizations,
            "report_metadata": self._generate_metadata(intent, parameters)
        }
    
    def _generate_report_content(self, insights: List[Dict[str, Any]], 
                               recommendations: List[Dict[str, Any]],
                               reasoning_steps: List[Dict[str, Any]],
                               intent: str, parameters: Dict[str, Any]) -> str:
        """生成完整的报告内容"""
        sections = []
        
        # 标题
        title = self._get_report_title(intent, parameters)
        sections.append(f"# {title}")
        
        # 执行摘要
        sections.append("## 一、执行摘要")
        sections.append("本报告基于多源数据采集和深度分析，为业务决策提供数据支撑。")
        
        # 分析过程（推理链）
        sections.append("## 二、分析过程")
        for step in reasoning_steps:
            sections.append(f"### {step['step']}. {step['reasoning']}")
            sections.append(f"- **计算方式**: {step['calculation']}")
            sections.append(f"- **分析结果**: {step['result']}")
        
        # 关键洞察
        sections.append("## 三、关键洞察")
        for insight in insights:
            sections.append(f"### 📊 {insight['title']}")
            sections.append(f"- **分类**: {self._get_category_label(insight['category'])}")
            sections.append(f"- **内容**: {insight['content']}")
        
        # 建议措施
        sections.append("## 四、建议措施")
        for rec in recommendations:
            priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(rec["priority"], "⚪")
            sections.append(f"### {priority_icon} {rec['title']}")
            sections.append(f"- **优先级**: {self._get_priority_label(rec['priority'])}")
            sections.append(f"- **关联洞察**: {rec['insight_id']}")
            sections.append(f"- **行动建议**: {rec['action']}")
        
        # 附录
        sections.append("## 五、附录")
        sections.append(f"- 分析时间范围: {parameters.get('time_range', '自定义')}")
        sections.append(f"- 分析业务单元: {', '.join(parameters.get('business_units', []))}")
        sections.append(f"- 分析地域范围: {', '.join(parameters.get('regions', []))}")
        
        return "\n".join(sections)
    
    def _get_report_title(self, intent: str, parameters: Dict[str, Any]) -> str:
        """根据意图生成报告标题"""
        intent_titles = {
            "sales_analysis": "销售数据分析报告",
            "customer_analysis": "客户分析报告",
            "inventory_analysis": "库存分析报告",
            "financial_analysis": "财务分析报告",
            "market_analysis": "市场分析报告",
            "general_analysis": "综合分析报告"
        }
        
        title = intent_titles.get(intent, "业务分析报告")
        time_range = parameters.get("time_range", "")
        if time_range:
            time_label = {"this_month": "本月", "last_month": "上月", "this_quarter": "本季度",
                         "year_over_year": "同比分析", "month_over_month": "环比分析"}.get(time_range, time_range)
            title += f" - {time_label}"
        
        return title
    
    def _get_category_label(self, category: str) -> str:
        """获取分类标签"""
        labels = {
            "performance": "业绩表现",
            "regional": "区域分析",
            "customer": "客户分析",
            "segmentation": "客户分层",
            "engagement": "客户参与度"
        }
        return labels.get(category, category)
    
    def _get_priority_label(self, priority: str) -> str:
        """获取优先级标签"""
        labels = {"high": "高", "medium": "中", "low": "低"}
        return labels.get(priority, priority)
    
    def _generate_executive_summary(self, insights: List[Dict[str, Any]], 
                                   recommendations: List[Dict[str, Any]]) -> str:
        """生成执行摘要"""
        summary_lines = ["## 执行摘要"]
        
        # 关键发现数量
        summary_lines.append(f"- 本次分析共发现 **{len(insights)}** 个关键洞察")
        
        # 高优先级建议
        high_priority = [r for r in recommendations if r["priority"] == "high"]
        summary_lines.append(f"- 提出 **{len(high_priority)}** 条高优先级建议")
        
        # 核心洞察摘要
        if insights:
            summary_lines.append("\n### 核心发现")
            for insight in insights[:2]:
                summary_lines.append(f"- {insight['title']}: {insight['content'][:50]}...")
        
        return "\n".join(summary_lines)
    
    def _generate_visualizations(self, insights: List[Dict[str, Any]], parameters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成可视化数据定义"""
        visualizations = []
        
        # 销售趋势图
        if any(i["category"] == "performance" for i in insights):
            visualizations.append({
                "type": "line_chart",
                "title": "销售趋势",
                "data": {
                    "labels": ["第1周", "第2周", "第3周", "第4周"],
                    "datasets": [
                        {"name": "本期销售额", "data": [45000, 52000, 48000, 58000]},
                        {"name": "上期销售额", "data": [38000, 44000, 42000, 48000]}
                    ]
                }
            })
        
        # 区域分布饼图
        if any(i["category"] == "regional" for i in insights):
            visualizations.append({
                "type": "pie_chart",
                "title": "区域销售占比",
                "data": {
                    "labels": ["华北", "华东", "华南", "西南"],
                    "values": [35, 30, 25, 10]
                }
            })
        
        # 客户分群柱状图
        if any(i["category"] in ["segmentation", "customer"] for i in insights):
            visualizations.append({
                "type": "bar_chart",
                "title": "客户价值分布",
                "data": {
                    "labels": ["高价值", "中等价值", "低价值"],
                    "values": [25, 45, 30]
                }
            })
        
        return visualizations
    
    def _generate_metadata(self, intent: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """生成报告元数据"""
        return {
            "report_type": intent,
            "time_range": parameters.get("time_range", "custom"),
            "business_units": parameters.get("business_units", []),
            "regions": parameters.get("regions", []),
            "generated_at": "2024-01-15T10:30:00",
            "version": "1.0"
        }