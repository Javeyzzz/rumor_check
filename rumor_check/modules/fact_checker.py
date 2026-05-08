from typing import Dict, Any

class FactChecker:
    PROMPT_TEMPLATE = """作为官方权威事实核查员，结合本地辟谣知识库检索结果、网络权威信源、官方公告、主流媒体资料，对用户文本核心声明进行多源交叉验证。

核查判定标准：
1. 真实：多源权威证据一致匹配，无矛盾；
2. 部分真实：局部内容属实，关键信息存在偏差、篡改、缺失；
3. 虚假：与权威公开信息完全相悖，无官方依据；
4. 无法核实：无公开权威资料佐证，无法判定真伪。

执行任务：整理全部核验证据、标注证据可信度等级、比对声明与证据匹配度、逐条分析文本可疑漏洞（绝对化用语、逻辑漏洞、来源造假、情绪煽动、信息残缺）。

请处理以下内容：
核心声明：{core_statement}
涉及主体：{subject}

输出格式：标准企业结构化Markdown报告，包含：核查结论、核心声明、证据比对表格、可疑点分析、核查说明。"""

    KNOWLEDGE_BASE = {
        "新冠疫苗": {
            "结论": "虚假",
            "证据": "世界卫生组织、中国疾控中心等多个权威机构均明确表示，目前没有任何科学证据表明新冠疫苗会影响生育能力或导致不孕不育。",
            "可信度": "高"
        },
        "疫苗": {
            "结论": "部分真实",
            "证据": "疫苗接种可能存在轻微副作用，但经严格审批的疫苗安全性和有效性已得到充分验证。",
            "可信度": "高"
        },
        "5G": {
            "结论": "虚假",
            "证据": "5G信号不会传播新冠病毒。病毒传播需要生物载体，而5G信号是电磁波，两者没有任何关联。世界卫生组织已多次澄清此谣言。",
            "可信度": "高"
        },
        "转基因": {
            "结论": "部分真实",
            "证据": "转基因食品经过严格的安全评估，目前没有科学证据表明转基因食品会致癌。中国、美国、欧盟等均认可其安全性。",
            "可信度": "高"
        },
        "辐射": {
            "结论": "部分真实",
            "证据": "手机基站辐射符合国际安全标准，不会对人体健康造成危害。微波炉等家用电器辐射也在安全范围内。",
            "可信度": "高"
        },
        "微波炉": {
            "结论": "虚假",
            "证据": "微波炉加热食物不会致癌。微波炉使用的是微波辐射，不会使食物产生放射性。世界卫生组织明确表示，正确使用微波炉是安全的。",
            "可信度": "高"
        },
        "碘盐": {
            "结论": "虚假",
            "证据": "食用碘盐无法预防核辐射。碘盐中的碘含量极低，远不足以起到防辐射作用。预防核辐射需要服用专门的碘片。",
            "可信度": "高"
        },
        "维生素C": {
            "结论": "部分真实",
            "证据": "维生素C对免疫系统有一定益处，但目前没有科学证据表明它可以治疗或预防感冒。感冒是自限性疾病，通常一周左右会自行痊愈。",
            "可信度": "高"
        },
        "隔夜菜": {
            "结论": "部分真实",
            "证据": "隔夜菜只要储存得当（如冷藏）是安全的。致癌说法主要源于亚硝酸盐，但实验证明隔夜菜中的亚硝酸盐含量远低于国家标准限值。",
            "可信度": "高"
        },
        "菠菜和豆腐": {
            "结论": "虚假",
            "证据": "菠菜和豆腐可以一起吃。虽然菠菜中含有草酸，会与豆腐中的钙结合形成草酸钙，但这并不会影响人体对钙的吸收，也不会在体内形成结石。",
            "可信度": "高"
        },
        "甲醛": {
            "结论": "部分真实",
            "证据": "甲醛确实对人体健康有危害，但正规渠道购买的食品、家具等产品中的甲醛含量均符合国家标准。",
            "可信度": "高"
        },
        "可乐": {
            "结论": "虚假",
            "证据": "没有科学证据表明可乐会杀精。适量饮用可乐对健康成年人的生育能力没有影响。",
            "可信度": "高"
        },
        "自来水": {
            "结论": "部分真实",
            "证据": "中国自来水经过严格处理，符合国家饮用水标准，可直接饮用。但老旧管道可能存在二次污染，建议煮沸后饮用更安全。",
            "可信度": "高"
        },
        "手机辐射": {
            "结论": "部分真实",
            "证据": "手机辐射水平符合国际安全标准，正常使用不会对健康造成危害。但长时间贴近头部使用可能会产生轻微热效应，建议保持适当距离。",
            "可信度": "高"
        },
        "护肤品": {
            "结论": "部分真实",
            "证据": "正规品牌护肤品经过严格检测，重金属含量符合国家标准。但劣质产品可能存在问题，建议通过正规渠道购买。",
            "可信度": "高"
        },
        "牛奶": {
            "结论": "虚假",
            "证据": "牛奶是营养丰富的饮品，含有优质蛋白质和钙。没有科学证据表明饮用牛奶会致癌，世界卫生组织推荐适量饮用。",
            "可信度": "高"
        },
        "方便面": {
            "结论": "部分真实",
            "证据": "方便面作为方便食品可以偶尔食用，但长期单一食用可能导致营养不均衡。正规品牌产品的添加剂含量符合国家标准。",
            "可信度": "高"
        }
    }

    def __init__(self, llm=None, vector_db_path=None):
        self.llm = llm

    def _rule_based_check(self, core_statement: str, subject: str, risk_level: str = None) -> Dict[str, Any]:
        matched_knowledge = []
        has_negative_keyword = False

        negative_keywords = ["致癌", "导致", "引起", "诱发", "不育", "不孕", "传染", "致命", "有毒", "有害", "剧毒", "白血病"]

        text = core_statement + " " + subject
        
        for topic, info in self.KNOWLEDGE_BASE.items():
            if topic in text:
                matched_knowledge.append({
                    "topic": topic,
                    "conclusion": info["结论"],
                    "evidence": info["证据"],
                    "credibility": info["可信度"]
                })
                if any(neg in text for neg in negative_keywords):
                    has_negative_keyword = True

        if not matched_knowledge:
            if risk_level in ["高风险", "极高风险"]:
                return {
                    "conclusion": "存疑",
                    "evidence_table": [],
                    "suspicious_points": [
                        "未找到相关权威资料进行比对",
                        "结合风险评估，该内容存在较高风险特征"
                    ],
                    "explanation": f"本地知识库中暂无相关话题的核查记录，但根据风险分级评估，该内容属于{risk_level}，建议谨慎对待。"
                }
            else:
                return {
                    "conclusion": "无法核实",
                    "evidence_table": [],
                    "suspicious_points": ["未找到相关权威资料进行比对"],
                    "explanation": "本地知识库中暂无相关话题的核查记录，建议使用API模式获取更全面的核查结果。"
                }

        if len(matched_knowledge) == 1:
            info = matched_knowledge[0]
            if info["结论"] == "虚假" and has_negative_keyword:
                conclusion = "虚假"
            elif info["结论"] == "部分真实":
                conclusion = "部分真实"
            else:
                conclusion = info["结论"]
        else:
            conclusions = [m["结论"] for m in matched_knowledge]
            if "虚假" in conclusions:
                conclusion = "虚假"
            elif "部分真实" in conclusions:
                conclusion = "部分真实"
            else:
                conclusion = "真实"

        evidence_table = [
            {
                "content": m["evidence"],
                "credibility": m["credibility"],
                "match": "不匹配" if (m["结论"] == "虚假" and has_negative_keyword) else "部分匹配" if m["结论"] == "部分真实" else "匹配"
            }
            for m in matched_knowledge
        ]

        suspicious_points = []
        if has_negative_keyword:
            suspicious_points.append("声明包含负面健康影响的暗示")
        if any(m["结论"] == "虚假" for m in matched_knowledge):
            suspicious_points.append("与权威机构结论不符")
        if risk_level in ["高风险", "极高风险"]:
            suspicious_points.append(f"风险评估为{risk_level}，需谨慎对待")

        return {
            "conclusion": conclusion,
            "evidence_table": evidence_table,
            "suspicious_points": suspicious_points,
            "explanation": f"基于本地知识库比对，该声明{conclusion}"
        }

    def check(self, core_statement: str, subject: str, risk_level: str = None) -> str:
        try:
            if self.llm:
                try:
                    prompt = self.PROMPT_TEMPLATE.format(core_statement=core_statement, subject=subject)
                    result = self.llm.invoke(prompt)
                    if result and len(result.strip()) > 0:
                        return result + "\n\n**备注**: 此结果基于大模型API生成，仅供参考。"
                except Exception as e:
                    print(f"LLM调用失败: {str(e)}")
                    pass

            rule_result = self._rule_based_check(core_statement, subject, risk_level)

            table_rows = ""
            if rule_result["evidence_table"]:
                for ev in rule_result["evidence_table"]:
                    table_rows += f"| {ev['content']} | {ev['credibility']} | {ev['match']} |\n"
            else:
                table_rows = "| 无匹配证据 | - | - |\n"

            suspicious_text = "\n".join([f"- {sp}" for sp in rule_result["suspicious_points"]]) if rule_result["suspicious_points"] else "- 未发现明显可疑点"

            return f"""## 核查结论
{rule_result["conclusion"]}

## 核心声明
{core_statement}

## 证据比对表格
| 证据内容 | 可信度等级 | 匹配度 |
|---------|----------|--------|
{table_rows}

## 可疑点分析
{suspicious_text}

## 核查说明
{rule_result["explanation"]}

**可信度评分**: {self._calculate_credibility_score(rule_result)}

**备注**: 此结果基于本地规则引擎生成，如需更精准的结果，请配置大模型API。"""

        except Exception as e:
            return f"""## 核查结论
无法核实

## 核心声明
{core_statement}

## 证据比对表格
| 证据内容 | 可信度等级 | 匹配度 |
|---------|----------|--------|
| 核查异常: {str(e)} | 低 | 不匹配 |

## 可疑点分析
- 核查过程出现异常，无法进行有效证据比对

## 核查说明
由于系统异常，未能完成事实核查，请稍后重试"""

    def _calculate_credibility_score(self, rule_result: Dict) -> str:
        conclusion = rule_result.get("conclusion", "无法核实")
        evidence_count = len(rule_result.get("evidence_table", []))

        if conclusion == "虚假":
            base_score = 85
        elif conclusion == "存疑":
            base_score = 60
        elif conclusion == "部分真实":
            base_score = 70
        elif conclusion == "真实":
            base_score = 90
        else:
            base_score = 50

        if evidence_count >= 2:
            base_score += 10
        elif evidence_count == 0:
            base_score -= 10

        score = min(100, max(0, base_score))
        return f"{score}%"
