import json
import re
from typing import Dict, Any, List

class ContentClassifier:
    PROMPT_TEMPLATE = """作为企业舆情内容审核专家，逐句拆解文本，区分四类内容属性：事实陈述、主观观点、情绪化表达、煽动性表达。

分类定义：
1. 事实陈述：客观可验证、无情绪、无主观评价；
2. 主观观点：个人评价、看法、判断，无法真伪验证；
3. 情绪化表达：宣泄情绪、抱怨、焦虑、感叹，无恶意煽动；
4. 煽动性表达：引导对立、煽动恐慌、诱导转发、制造舆论矛盾。

执行任务：逐句标注类型与判定依据、统计四类内容占比、判定文本整体舆情倾向、输出舆情风险提示。

请处理以下文本：
{text}

输出格式：标准JSON格式，包含字段：sentence_analysis（数组，每元素含sentence、category、reason）、category_ratio（对象，各类型占比）、overall_tendency（舆情倾向）、risk_warning（风险提示）"""

    def __init__(self, llm=None):
        self.llm = llm

    def _split_sentences(self, text: str) -> List[str]:
        pattern = r'([。！？；：])'
        parts = re.split(pattern, text)
        sentences = []
        for i in range(0, len(parts)-1, 2):
            sentence = parts[i] + parts[i+1]
            sentence = sentence.strip()
            if sentence:
                sentences.append(sentence)
        if parts and parts[-1].strip() and parts[-1].strip() not in ['。', '！', '？', '；', '：']:
            last = parts[-1].strip()
            if last:
                sentences.append(last)
        return sentences if sentences else [text]

    def _analyze_sentence(self, sentence: str) -> Dict[str, str]:
        keywords = {
            "煽动性": {
                "patterns": ["必须", "一定要", "大家快", "赶紧", "转发", "扩散", "抵制", "反对", "打倒", "不转", "不见得", "滚出", "下课", "严惩", "呼吁"],
                "reason": "包含煽动性关键词"
            },
            "情绪化": {
                "patterns": ["太", "非常", "真的", "简直", "气死", "无语", "恶心", "开心", "难过", "愤怒", "震惊", "可怕", "吓人", "恐怖", "高兴", "激动", "失望", "遗憾"],
                "reason": "包含情绪化关键词"
            },
            "主观观点": {
                "patterns": ["我觉得", "我认为", "应该", "可能", "也许", "大概", "似乎", "好像", "感觉", "相信", "希望", "期待", "据说", "听说"],
                "reason": "包含主观表达关键词"
            }
        }

        sentence_lower = sentence.lower()

        for category, info in keywords.items():
            if any(k in sentence_lower for k in info["patterns"]):
                return {"sentence": sentence, "category": category, "reason": info["reason"], "confidence": 0.85}

        if re.match(r'^[\u4e00-\u9fff0-9，。！？、；：\s]+$', sentence) and len(sentence) > 10:
            if not any(c in sentence for c in ["我", "你", "他", "她", "觉得", "认为", "相信"]):
                return {"sentence": sentence, "category": "事实陈述", "reason": "客观描述，无主观评价", "confidence": 0.75}

        return {"sentence": sentence, "category": "事实陈述", "reason": "无法明确分类，默认判定为事实陈述", "confidence": 0.6}

    def _rule_based_classify(self, text: str) -> Dict[str, Any]:
        sentences = self._split_sentences(text)
        sentence_analysis = [self._analyze_sentence(s) for s in sentences]

        total = len(sentence_analysis)
        category_counts = {}
        for item in sentence_analysis:
            cat = item["category"]
            category_counts[cat] = category_counts.get(cat, 0) + 1

        category_ratio = {}
        for cat, count in category_counts.items():
            category_ratio[cat] = round(count / total * 100, 1)

        inflammatory_count = category_counts.get("煽动性表达", 0)
        emotional_count = category_counts.get("情绪化表达", 0)
        factual_count = category_counts.get("事实陈述", 0)
        opinion_count = category_counts.get("主观观点", 0)

        if inflammatory_count > 0:
            overall_tendency = "负面"
            risk_warning = "高风险"
            risk_score = 85 + inflammatory_count * 5
        elif emotional_count > factual_count and emotional_count > 2:
            overall_tendency = "偏负面"
            risk_warning = "中风险"
            risk_score = 60 + emotional_count * 5
        elif opinion_count > factual_count and opinion_count > 2:
            overall_tendency = "中性偏主观"
            risk_warning = "低风险"
            risk_score = 40 + opinion_count * 3
        else:
            overall_tendency = "中性"
            risk_warning = "低风险"
            risk_score = 30

        return {
            "sentence_analysis": sentence_analysis,
            "category_ratio": category_ratio,
            "overall_tendency": overall_tendency,
            "risk_warning": risk_warning,
            "risk_score": min(100, risk_score),
            "mode": "rule"
        }

    def classify(self, text: str) -> Dict[str, Any]:
        try:
            if self.llm:
                try:
                    prompt = self.PROMPT_TEMPLATE.format(text=text)
                    result = self.llm.invoke(prompt)
                    
                    # 尝试提取JSON
                    json_start = result.find('{')
                    json_end = result.rfind('}')
                    if json_start != -1 and json_end != -1:
                        json_str = result[json_start:json_end+1]
                        json_result = json.loads(json_str)
                    else:
                        json_result = json.loads(result)
                    
                    json_result["mode"] = "api"
                    return json_result
                except Exception as e:
                    print(f"LLM调用失败: {str(e)}")
                    pass

            result = self._rule_based_classify(text)
            return result
        except Exception as e:
            sentences = self._split_sentences(text)
            return {
                "sentence_analysis": [{"sentence": s, "category": "事实陈述", "reason": f"分析异常: {str(e)}", "confidence": 0} for s in sentences],
                "category_ratio": {"事实陈述": 100.0},
                "overall_tendency": "未知",
                "risk_warning": "分类异常，建议人工复核",
                "risk_score": 50,
                "mode": "error"
            }