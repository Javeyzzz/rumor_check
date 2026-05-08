from datetime import datetime
from typing import Dict, Any
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

class ReportGenerator:
    def __init__(self):
        pass

    def generate(self,
                 risk_result: Dict[str, Any],
                 extract_result: Dict[str, Any],
                 fact_result: str,
                 content_result: Dict[str, Any]) -> str:
        current_time = datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")

        # 提取风险分级信息
        risk_level = risk_result.get('risk_level', '未判定')
        confidence = risk_result.get('confidence', 0)
        risk_reason = risk_result.get('risk_reason', '无')
        handle_suggestion = risk_result.get('handle_suggestion', '无')

        # 提取关键信息
        core_statement = extract_result.get('core_statement', '未抽取')
        subject = extract_result.get('subject', '未知')
        time_val = extract_result.get('time', '无')
        location = extract_result.get('location', '无')
        source = extract_result.get('source', '未知')
        suspicious_points = extract_result.get('suspicious_points', [])

        # 提取内容属性
        overall_tendency = content_result.get('overall_tendency', '未知')
        risk_warning = content_result.get('risk_warning', '未知')
        risk_score = content_result.get('risk_score', 50)
        category_ratio = content_result.get('category_ratio', {})

        # 生成结论
        final_conclusion = self._determine_final_conclusion(risk_level, fact_result)

        report = f"""# 网络谣言事实核查报告

---

## 一、核查基本信息

| 项目 | 内容 |
|------|------|
| 核查文本 | {risk_result.get('clean_text', '')[:80]}... |
| 核查时间 | {current_time} |
| 核查方式 | {"大模型API智能核查" if risk_result.get('mode') == 'api' else "本地规则引擎核查"} |
| 分析模式 | {risk_result.get('mode', 'rule').upper()} |

---

## 二、核查流程概述

1. **文本预处理**：清洗乱码、表情、符号，脱敏敏感信息
2. **风险分级判定**：基于企业四级分级标准进行风险评估
3. **关键信息抽取**：提取核心声明、主体、时间、地点、来源等
4. **事实核查比对**：结合本地知识库进行多源交叉验证
5. **内容属性分类**：区分事实陈述、主观观点、情绪化表达、煽动性表达
6. **报告生成**：整合所有结果生成标准化核查报告

---

## 三、核心信息摘要

| 字段 | 内容 |
|------|------|
| 核心声明 | {core_statement} |
| 涉及主体 | {subject} |
| 提及时间 | {time_val} |
| 提及地点 | {location} |
| 信息来源 | {source} |

---

## 四、风险等级评估

### 评估结果
**风险等级**：{self._format_risk_level(risk_level)}

**可信度评分**：{confidence * 100:.0f}%

### 判定依据
{risk_reason}

### 处理建议
{handle_suggestion}

### 敏感信息统计
{self._format_sensitive_info(risk_result.get('sensitive_info', []))}

---

## 五、详细核查分析

{fact_result}

---

## 六、内容属性分析

### 整体舆情倾向
**倾向判定**：{overall_tendency}

### 风险提示
**风险等级**：{risk_warning}

### 风险评分
**风险评分**：{risk_score}/100

### 内容占比统计
{self._format_category_ratio(category_ratio)}

---

## 七、可疑漏洞总结

{self._format_suspicious_points(suspicious_points)}

---

## 八、最终核查结论

{final_conclusion}

---

## 九、企业处置建议

1. 根据风险等级采取相应管控措施
2. 高风险内容建议人工复核确认
3. 涉及敏感信息需按企业数据安全规范处理
4. 建立舆情监测机制，跟踪相关内容传播

---

## 十、舆情风险提示

⚠️ **风险预警**：{risk_warning}

---

*报告生成时间：{current_time}*
*报告版本：V1.0*
*技术支持：网络谣言辨识与事实核查智能助手系统*
"""
        return report

    def _format_risk_level(self, level: str) -> str:
        color_map = {
            "低风险": "🟢 低风险",
            "中风险": "🟡 中风险",
            "高风险": "🟠 高风险",
            "极高风险": "🔴 极高风险"
        }
        return color_map.get(level, level)

    def _format_sensitive_info(self, sensitive_info: list) -> str:
        if not sensitive_info:
            return "未检测到敏感信息"
        result = ""
        for item in sensitive_info:
            if isinstance(item, dict):
                result += f"- {item.get('type', '未知')}：{item.get('value', '未知')}\n"
            else:
                result += f"- {item}\n"
        return result

    def _format_category_ratio(self, ratio: dict) -> str:
        if not ratio:
            return "无占比统计数据"
        result = "| 内容类型 | 占比 |\n|----------|------|\n"
        for category, percentage in ratio.items():
            result += f"| {category} | {percentage}% |\n"
        return result

    def _format_suspicious_points(self, points: list) -> str:
        if not points:
            return "未发现可疑点"
        result = ""
        for i, point in enumerate(points, 1):
            result += f"{i}. {point}\n"
        return result

    def _determine_final_conclusion(self, risk_level: str, fact_result: str) -> str:
        if "极高风险" in risk_level:
            if "虚假" in fact_result:
                return "该内容为极高风险谣言，建议立即采取管控措施，严禁传播"
            return "该内容风险等级极高，建议立即人工复核确认"
        elif "高风险" in risk_level:
            if "虚假" in fact_result:
                return "该内容存在较高谣言风险，建议核实后谨慎传播"
            return "该内容风险等级较高，建议人工复核确认"
        elif "中风险" in risk_level:
            return "该内容存在一定风险，建议持续关注并补充权威来源"
        else:
            return "该内容风险较低，可正常传播，但仍需保持关注"

    def generate_docx(self,
                      risk_result: Dict[str, Any],
                      extract_result: Dict[str, Any],
                      fact_result: str,
                      content_result: Dict[str, Any]) -> bytes:
        """生成docx格式的核查报告"""
        doc = Document()
        
        # 设置默认字体
        style = doc.styles['Normal']
        font = style.font
        font.name = '微软雅黑'
        font.size = Pt(11)
        
        # 标题
        title = doc.add_heading('网络谣言事实核查报告', 0)
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        
        # 添加日期
        current_time = datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")
        doc.add_paragraph(f'报告生成时间：{current_time}')
        doc.add_paragraph(f'报告版本：V1.0')
        doc.add_paragraph(f'技术支持：网络谣言辨识与事实核查智能助手系统')
        
        # 一、核查基本信息
        doc.add_heading('一、核查基本信息', level=1)
        doc.add_paragraph(f"核查文本：{risk_result.get('clean_text', '')[:100]}...")
        doc.add_paragraph(f"核查时间：{current_time}")
        doc.add_paragraph(f"核查方式：{'大模型API智能核查' if risk_result.get('mode') == 'api' else '本地规则引擎核查'}")
        doc.add_paragraph(f"分析模式：{risk_result.get('mode', 'rule').upper()}")
        
        # 二、核心信息摘要
        doc.add_heading('二、核心信息摘要', level=1)
        doc.add_paragraph(f"核心声明：{extract_result.get('core_statement', '未抽取')}")
        doc.add_paragraph(f"涉及主体：{extract_result.get('subject', '未知')}")
        doc.add_paragraph(f"提及时间：{extract_result.get('time', '无')}")
        doc.add_paragraph(f"提及地点：{extract_result.get('location', '无')}")
        doc.add_paragraph(f"信息来源：{extract_result.get('source', '未知')}")
        
        # 三、风险等级评估
        doc.add_heading('三、风险等级评估', level=1)
        risk_level = risk_result.get('risk_level', '未判定')
        confidence = risk_result.get('confidence', 0)
        
        # 根据风险等级计算显示的可信度（与网页保持一致）
        if risk_level == '极高风险':
            display_confidence = max(5, confidence * 20)
        elif risk_level == '高风险':
            display_confidence = max(15, confidence * 40)
        elif risk_level == '中风险':
            display_confidence = min(65, confidence * 70 + 30)
        elif risk_level == '低风险':
            display_confidence = min(95, confidence * 100)
        else:
            display_confidence = confidence * 100
        
        doc.add_paragraph(f"风险等级：{self._format_risk_level(risk_level)}")
        doc.add_paragraph(f"可信度评分：{display_confidence:.0f}%")
        doc.add_paragraph(f"判定依据：{risk_result.get('risk_reason', '无')}")
        doc.add_paragraph(f"处理建议：{risk_result.get('handle_suggestion', '无')}")
        
        # 四、详细核查分析
        doc.add_heading('四、详细核查分析', level=1)
        doc.add_paragraph(fact_result)
        
        # 五、内容属性分析
        doc.add_heading('五、内容属性分析', level=1)
        doc.add_paragraph(f"整体舆情倾向：{content_result.get('overall_tendency', '未知')}")
        doc.add_paragraph(f"风险提示：{content_result.get('risk_warning', '未知')}")
        doc.add_paragraph(f"风险评分：{content_result.get('risk_score', 50)}/100")
        
        # 六、可疑漏洞总结
        doc.add_heading('六、可疑漏洞总结', level=1)
        suspicious_points = extract_result.get('suspicious_points', [])
        if suspicious_points:
            for i, point in enumerate(suspicious_points, 1):
                doc.add_paragraph(f"{i}. {point}")
        else:
            doc.add_paragraph("未发现可疑点")
        
        # 七、最终核查结论
        doc.add_heading('七、最终核查结论', level=1)
        final_conclusion = self._determine_final_conclusion(risk_level, fact_result)
        doc.add_paragraph(final_conclusion)
        
        # 八、企业处置建议
        doc.add_heading('八、企业处置建议', level=1)
        doc.add_paragraph("1. 根据风险等级采取相应管控措施")
        doc.add_paragraph("2. 高风险内容建议人工复核确认")
        doc.add_paragraph("3. 涉及敏感信息需按企业数据安全规范处理")
        doc.add_paragraph("4. 建立舆情监测机制，跟踪相关内容传播")
        
        # 保存为字节流
        from io import BytesIO
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.read()
