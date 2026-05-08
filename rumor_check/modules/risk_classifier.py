"""
谣言风险分级模块
负责对网络文本进行风险评估，采用企业四级分级标准：低风险/中风险/高风险/极高风险

核心功能:
1. 文本清洗和脱敏处理
2. 基于规则的风险分级
3. LLM增强的智能分级（可选）
4. 生成风险原因和处理建议
"""

import json
import re
from typing import Dict, Any


class RumorRiskClassifier:
    """
    谣言风险分类器
    
    支持两种模式：
    - API模式：使用LLM进行智能风险评估
    - 规则模式：基于关键词匹配的风险评估
    
    属性:
        llm: LLM实例，若提供则使用API模式，否则使用规则模式
    """
    
    # LLM提示词模板，用于智能风险评估
    PROMPT_TEMPLATE = """作为企业级谣言风险评估专家，对输入网络文本进行标准化审核分级，仅输出标准JSON格式，无多余解释。

风险分级标准：
1. 低风险：内容客观真实、来源清晰、无夸张煽动、无信息缺失；
2. 中风险：内容部分属实、来源模糊、存在轻微夸张修饰、无恶意误导；
3. 高风险：内容存在虚假偏差、来源不明、带有煽动焦虑、信息残缺易误导大众；
4. 极高风险：内容完全虚假、恶意造谣、带对立煽动、易引发网络舆情危机。

执行任务：清洗文本去除乱码、表情、符号、无效内容；脱敏手机号、身份证、私密信息；精准判定风险等级；撰写详细判定依据；输出企业审核处理建议；统计脱敏敏感信息。

固定输出JSON字段：clean_text、risk_level、risk_reason、handle_suggestion、sensitive_info

请处理以下文本：
{text}

输出JSON格式：{{"clean_text":"","risk_level":"","risk_reason":"","handle_suggestion":"","sensitive_info":[]}}"""

    def __init__(self, llm=None):
        """
        初始化风险分类器
        
        Args:
            llm: 可选的LLM实例，用于智能风险评估
        """
        self.llm = llm

    def _clean_text(self, text: str) -> str:
        """
        清洗文本，去除特殊字符和多余空白
        
        Args:
            text: 原始文本
            
        Returns:
            清洗后的文本
        """
        # 保留中文、英文、数字和基本标点符号
        text = re.sub(r'[^\u4e00-\u9fff0-9a-zA-Z\s，。！？；：、""''（）()《》<>【】\-\—]', '', text)
        # 合并多余空白字符
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _desensitize(self, text: str) -> tuple:
        """
        对文本中的敏感信息进行脱敏处理
        
        Args:
            text: 原始文本
            
        Returns:
            (脱敏后的文本, 敏感信息列表)
        """
        sensitive_info = []
        
        # 匹配手机号并脱敏
        phone_pattern = r'1[3-9]\d{9}'
        phones = re.findall(phone_pattern, text)
        if phones:
            sensitive_info.append(f"手机号: {len(phones)}个")
            text = re.sub(phone_pattern, '[手机号脱敏]', text)
        
        # 匹配身份证号并脱敏
        id_pattern = r'\d{17}[\dXx]'
        ids = re.findall(id_pattern, text)
        if ids:
            sensitive_info.append(f"身份证: {len(ids)}个")
            text = re.sub(id_pattern, '[身份证脱敏]', text)
        
        return text, sensitive_info

    def _rule_based_classify(self, text: str) -> Dict[str, Any]:
        """
        基于规则的风险分类
        
        使用关键词匹配和规则引擎进行风险评估，支持企业四级风险分级
        
        Args:
            text: 清洗后的文本
            
        Returns:
            风险评估结果字典，包含风险等级、原因、处理建议等
        """
        risk_level = "低风险"
        risk_reason = []
        handle_suggestion = "内容正常，可正常传播"
        confidence = 0.90  # 默认可信度

        # 风险关键词定义
        keywords_high_risk = ["致癌", "导致", "引起", "诱发", "不育", "不孕", "传染", "致命", "有毒", "有害"]
        keywords_exaggeration = ["绝对", "肯定", "一定", "必须", "唯一", "所有", "全部"]
        keywords_induction = ["不转", "转发", "扩散", "必看", "紧急"]
        keywords_shock = ["震惊", "可怕", "吓人", "恐怖", "曝光", "机密"]

        risk_score = 0

        # 检测高风险健康类关键词
        if any(kw in text for kw in keywords_high_risk):
            risk_reason.append("包含负面健康影响的夸张表述")
            risk_score += 30
            # 检测过度使用感叹号（情绪煽动）
            if text.count('！') + text.count('!') >= 3:
                risk_reason.append("使用过多感叹号，存在情绪煽动")
                risk_score += 20

        # 检测绝对化用语
        if any(kw in text for kw in keywords_exaggeration):
            risk_reason.append("使用绝对化用语")
            risk_score += 15

        # 检测诱导转发行为
        if any(kw in text for kw in keywords_induction):
            risk_reason.append("存在诱导转发行为")
            risk_score += 20

        # 检测震惊体表述
        if any(kw in text for kw in keywords_shock):
            risk_reason.append("使用震惊体表述吸引眼球")
            risk_score += 10

        # 疫苗相关谣言（极端高危）
        if "疫苗" in text and any(kw in text for kw in ["不孕", "不育", "致癌", "死亡"]):
            risk_reason.append("涉及疫苗的极端负面谣言")
            risk_score = 100

        # 5G相关谣言（极端高危）
        if "5G" in text and ("病毒" in text or "致癌" in text):
            risk_reason.append("涉及5G的虚假谣言")
            risk_score = 100

        # 根据风险分数确定等级
        if risk_score >= 80:
            risk_level = "极高风险"
            confidence = 0.15
            handle_suggestion = "此内容为高危谣言，严禁传播，建议举报"
        elif risk_score >= 60:
            risk_level = "高风险"
            confidence = 0.35
            handle_suggestion = "建议核实来源，谨慎传播"
        elif risk_score >= 30:
            risk_level = "中风险"
            confidence = 0.65
            handle_suggestion = "建议补充权威来源后再传播"
        else:
            risk_level = "低风险"
            confidence = 0.90
            risk_reason.append("内容表述客观，未发现明显风险特征")
            handle_suggestion = "内容正常，可正常传播"

        return {
            "clean_text": text,
            "risk_level": risk_level,
            "risk_reason": "; ".join(risk_reason) if risk_reason else "未发现明显风险",
            "handle_suggestion": handle_suggestion,
            "sensitive_info": [],
            "confidence": confidence,
            "mode": "rule",
            "risk_score": risk_score
        }

    def classify(self, text: str) -> Dict[str, Any]:
        """
        对文本进行风险分类
        
        优先使用LLM进行智能评估，失败时回退到规则引擎
        
        Args:
            text: 待分类的文本
            
        Returns:
            风险评估结果字典
            
        输出字段说明:
            clean_text: 清洗后的文本
            risk_level: 风险等级（低风险/中风险/高风险/极高风险）
            risk_reason: 风险判定依据
            handle_suggestion: 处理建议
            sensitive_info: 脱敏的敏感信息列表
            confidence: 可信度分数（0-1）
            mode: 分析模式（api/rule/error）
            risk_score: 内部风险评分
        """
        try:
            # 优先使用LLM进行智能评估
            if self.llm:
                try:
                    prompt = self.PROMPT_TEMPLATE.format(text=text)
                    result = self.llm.invoke(prompt)
                    
                    # 提取JSON结果（处理LLM可能返回多余内容的情况）
                    json_start = result.find('{')
                    json_end = result.rfind('}')
                    if json_start != -1 and json_end != -1:
                        json_str = result[json_start:json_end+1]
                        json_result = json.loads(json_str)
                    else:
                        json_result = json.loads(result)
                    
                    # 确保所有必填字段存在
                    required_fields = ["clean_text", "risk_level", "risk_reason", "handle_suggestion", "sensitive_info"]
                    for field in required_fields:
                        if field not in json_result:
                            json_result[field] = "" if field != "sensitive_info" else []
                    json_result["mode"] = "api"
                    json_result["confidence"] = 0.85
                    return json_result
                except Exception as e:
                    print(f"LLM调用失败，回退到规则引擎: {str(e)}")
                    pass

            # 使用规则引擎进行评估
            clean_text, sensitive_info = self._desensitize(self._clean_text(text))
            result = self._rule_based_classify(clean_text)
            result["sensitive_info"] = sensitive_info
            return result
        except Exception as e:
            # 处理异常情况
            return {
                "clean_text": text,
                "risk_level": "未判定",
                "risk_reason": f"分类异常: {str(e)}",
                "handle_suggestion": "请重新输入文本",
                "sensitive_info": [],
                "confidence": 0.0,
                "mode": "error"
            }