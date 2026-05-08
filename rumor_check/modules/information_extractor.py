"""
关键信息抽取模块
负责从网络文本中抽取结构化的关键信息，包括核心声明、涉及主体、时间、地点、来源和可疑点

核心功能:
1. 核心事实声明提取
2. 实体识别（人物、机构、产品、事件）
3. 时间信息抽取
4. 地点信息抽取
5. 信息来源判定
6. 可疑点初步筛查
"""

import json
import re
from typing import Dict, Any, List


class InformationExtractor:
    """
    信息抽取器
    
    支持两种模式：
    - API模式：使用LLM进行智能信息抽取
    - 规则模式：基于正则表达式和关键词匹配的信息抽取
    
    属性:
        llm: LLM实例，若提供则使用API模式，否则使用规则模式
        entity_keywords: 实体关键词词典
        time_patterns: 时间匹配正则表达式列表
    """
    
    # LLM提示词模板，用于智能信息抽取
    PROMPT_TEMPLATE = """作为企业级NLP信息抽取专家，对清洗后的网络文本做精准结构化提取，只输出标准JSON，禁止多余文本。精准提炼文本中需要被事实核验的核心事件，严禁主观篡改、扩写、脑补信息。

抽取字段定义：
1. core_statement：需要验证的唯一核心事实声明；
2. subject：事件涉及全部主体（人物、机构、产品、事件）；
3. time：文本提及时间，无则填无；
4. location：文本提及地点，无则填无；
5. source：信息传播来源（官方媒体/自媒体/网传/未知）；
6. suspicious_points：初步筛查的可疑点（仅罗列，不判定真假）。

输出要求：字段齐全、格式统一、信息精准、不遗漏关键事实、不添加主观内容。

请处理以下文本：
{text}

输出JSON格式：{{"core_statement":"","subject":"","time":"","location":"","source":"","suspicious_points":[]}}"""

    def __init__(self, llm=None):
        """
        初始化信息抽取器
        
        Args:
            llm: 可选的LLM实例，用于智能信息抽取
        """
        self.llm = llm
        
        # 实体关键词词典，用于识别文本中的关键实体
        self.entity_keywords = {
            '疾病': ['新冠', '疫苗', '癌症', '肿瘤', '病毒', '流感', '甲流', '乙肝', '肺炎', '艾滋病', '糖尿病', '高血压', '心脏病'],
            '食品': ['方便面', '可乐', '牛奶', '鸡蛋', '菠菜', '豆腐', '隔夜菜', '亚硝酸盐', '盐', '糖', '油', '添加剂'],
            '科技': ['5G', '4G', '6G', '基站', '辐射', '信号', '手机', '电脑', 'Wi-Fi', '蓝牙'],
            '权威': ['世卫组织', 'WHO', '中国疾控中心', '钟南山', '张文宏', '李兰娟', '国家卫健委', '国家统计局', '央视', '新华社'],
            '机构': ['国家统计局', '中国营养学会', '中国信通院', '工信部', '科技部', '教育部', '卫健委'],
            '产品': ['护肤品', '化妆品', '面膜', '洗发水', '牙膏', '保健品', '药品'],
            '政策': ['政策', '新规', '通知', '公告', '条例', '规定', '办法']
        }
        
        # 时间匹配正则表达式列表
        self.time_patterns = [
            r'(\d{4})年(\d{1,2})月(\d{1,2})日',    # 2024年1月1日
            r'(\d{4})-(\d{2})-(\d{2})',            # 2024-01-01
            r'(\d{4})年(\d{1,2})月',               # 2024年1月
            r'(\d{1,2})月(\d{1,2})日',             # 1月1日
            r'(\d{4})年',                          # 2024年
            r'(\d+)年前',                          # 3年前
            r'(\d+)个月前',                        # 6个月前
            r'(\d+)天前',                          # 7天前
            r'昨天|今天|明天|前天|后天',
            r'上周|本周|下周',
            r'上月|本月|下月',
            r'去年|今年|明年'
        ]

    def _extract_core_statement(self, text: str) -> str:
        """
        提取核心事实声明
        
        从文本中提取最关键的需要验证的事实陈述
        
        Args:
            text: 输入文本
            
        Returns:
            核心事实声明
        """
        # 去除括号内的内容
        text = re.sub(r'【.*?】|\[.*?\]|\(.*?\)', '', text)
        # 去除测试标记和风险等级标记
        text = text.replace('测试文本', '').replace('高风险', '').replace('中风险', '').replace('低风险', '').replace('极高风险', '').strip()
        
        # 按行分割并清洗
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if line.startswith('---') or line.startswith('==='):
                continue
            if '第1页' in line or '第2页' in line or '页码' in line:
                continue
            if '谣言核查' in line and ('社会民生' in line or '食品安全' in line or '科技' in line):
                continue
            if len(line) >= 5:
                cleaned_lines.append(line)
        
        text = '。'.join(cleaned_lines)
        
        # 按标点分割句子，寻找包含关键动词的句子
        sentences = re.split(r'[。！？；\n]', text)
        core_statements = []
        
        for sent in sentences:
            sent = sent.strip()
            if len(sent) >= 10:
                # 优先选择包含事实陈述动词的句子
                if any(keyword in sent for keyword in ['称', '说', '表示', '认为', '研究表明', '专家称', '据报道', '发现', '证实', '证明', '导致', '引起', '会', '含有', '不能', '有害', '致癌']):
                    return sent
                core_statements.append(sent)
        
        # 返回最长的句子作为核心声明
        if core_statements:
            return max(core_statements, key=len)
        
        return text[:150] if len(text) > 150 else text

    def _extract_subjects(self, text: str) -> str:
        """
        提取涉及的主体实体
        
        Args:
            text: 输入文本
            
        Returns:
            逗号分隔的主体列表
        """
        entities = set()
        
        # 匹配预定义的实体关键词
        for category, keywords in self.entity_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    entities.add(keyword)
        
        # 匹配人物头衔模式
        person_patterns = [
            r'([\u4e00-\u9fa5]{2,4})院士',
            r'([\u4e00-\u9fa5]{2,4})教授',
            r'([\u4e00-\u9fa5]{2,4})专家',
            r'([\u4e00-\u9fa5]{2,4})医生',
            r'([\u4e00-\u9fa5]{2,4})主任',
            r'钟南山|张文宏|李兰娟|袁隆平|屠呦呦'
        ]
        
        for pattern in person_patterns:
            matches = re.findall(pattern, text)
            entities.update(matches)
        
        # 匹配疾病名称
        disease_pattern = r'(癌症|肿瘤|心脏病|高血压|糖尿病|肺炎|流感|肝炎|艾滋病|白血病)'
        matches = re.findall(disease_pattern, text)
        entities.update(matches)
        
        # 匹配产品名称
        product_pattern = r'(方便面|可乐|牛奶|鸡蛋|菠菜|豆腐|护肤品|化妆品|保健品|药品|疫苗)'
        matches = re.findall(product_pattern, text)
        entities.update(matches)
        
        return ','.join(entities) if entities else '未识别出特定主体'

    def _extract_time(self, text: str) -> str:
        """
        提取时间信息
        
        Args:
            text: 输入文本
            
        Returns:
            提取到的时间字符串或"无"
        """
        for pattern in self.time_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return '无'

    def _extract_location(self, text: str) -> str:
        """
        提取地点信息
        
        Args:
            text: 输入文本
            
        Returns:
            提取到的地点字符串或"无"
        """
        provinces = ['北京', '上海', '天津', '重庆', '河北', '山西', '内蒙古', '辽宁', '吉林', '黑龙江',
                     '江苏', '浙江', '安徽', '福建', '江西', '山东', '河南', '湖北', '湖南', '广东',
                     '广西', '海南', '四川', '贵州', '云南', '西藏', '陕西', '甘肃', '青海', '宁夏', '新疆']
        
        cities = ['北京', '上海', '广州', '深圳', '杭州', '南京', '成都', '武汉', '西安', '重庆',
                  '天津', '苏州', '郑州', '长沙', '济南', '青岛', '沈阳', '大连', '哈尔滨', '长春',
                  '福州', '厦门', '南昌', '合肥', '昆明', '兰州', '乌鲁木齐', '呼和浩特', '南宁', '贵阳',
                  '太原', '石家庄', '唐山', '徐州', '佛山', '东莞', '无锡', '常州', '温州', '宁波',
                  '绍兴', '嘉兴', '金华', '台州', '泉州', '烟台', '潍坊', '淄博', '临沂', '威海',
                  '珠海', '中山', '惠州', '江门', '湛江', '茂名', '肇庆', '汕头', '韶关']
        
        # 优先匹配城市
        for city in cities:
            if city in text:
                return city
        
        # 其次匹配省份
        for province in provinces:
            if province in text:
                return province
        
        return '无'

    def _extract_source(self, text: str) -> str:
        """
        判定信息来源
        
        Args:
            text: 输入文本
            
        Returns:
            来源类型（官方媒体/自媒体/网传/未知）
        """
        official_keywords = ['新华社', '人民日报', '央视', '人民网', '新华网', '光明日报', '经济日报', 
                            '中国日报', '解放军报', '求是', '澎湃新闻', '财新网', '新京报', '南方周末']
        
        # 检测官方媒体
        for keyword in official_keywords:
            if keyword in text:
                return '官方媒体'
        
        # 检测微博来源
        weibo_keywords = ['微博', '博主', '网友', '爆料', '热搜', '话题', '评论']
        for keyword in weibo_keywords:
            if keyword in text:
                return '自媒体'
        
        # 检测微信来源
        chat_keywords = ['微信', '公众号', '朋友圈', '群聊', '聊天记录']
        for keyword in chat_keywords:
            if keyword in text:
                return '自媒体'
        
        # 检测视频平台来源
        video_keywords = ['抖音', '快手', 'B站', '小红书', '视频', '直播']
        for keyword in video_keywords:
            if keyword in text:
                return '自媒体'
        
        # 检测网传关键词
        rumor_keywords = ['网传', '听说', '据说', '有网友称', '知情人士', '内部消息', '小道消息']
        for keyword in rumor_keywords:
            if keyword in text:
                return '网传'
        
        # 检测官方机构
        official_orgs = ['国家统计局', '中国营养学会', '中国疾控中心', '卫健委', '工信部', '科技部', '教育部']
        for org in official_orgs:
            if org in text:
                return '官方媒体'
        
        return '未知'

    def _detect_suspicious_points(self, text: str) -> List[str]:
        """
        检测文本中的可疑点
        
        Args:
            text: 输入文本
            
        Returns:
            可疑点列表
        """
        suspicious_points = []
        
        # 检测感叹号使用情况
        exclamation_count = text.count('！') + text.count('!')
        if exclamation_count >= 3:
            suspicious_points.append('使用过多感叹号，存在情绪煽动倾向')
        elif exclamation_count >= 2:
            suspicious_points.append('使用感叹号较多，可能存在夸张表述')
        
        # 检测绝对化用语
        absolute_words = ['绝对', '肯定', '一定', '必须', '唯一', '所有', '全部', '完全', '根本', '彻底']
        if any(word in text for word in absolute_words):
            suspicious_points.append('使用绝对化用语，表述过于绝对')
        
        # 检测夸张性词汇
        exaggeration_words = ['震惊', '可怕', '吓人', '恐怖', '惨', '惊人', '惊天', '重磅', '重大']
        if any(word in text for word in exaggeration_words):
            suspicious_points.append('使用夸张性词汇吸引眼球')
        
        # 检测紧迫感词汇
        urgency_words = ['紧急', '速看', '快看', '必看', '赶紧', '立刻', '马上', '现在']
        if any(word in text for word in urgency_words):
            suspicious_points.append('营造紧迫感，催促读者行动')
        
        # 检测诱导转发词汇
        forwarding_words = ['转发', '扩散', '分享', '告诉朋友', '不转', '转给', '群发']
        if any(word in text for word in forwarding_words):
            suspicious_points.append('存在诱导转发行为')
        
        # 检测曝光体表述
        exposure_words = ['曝光', '揭秘', '内幕', '真相', '机密', '秘密', '爆料']
        if any(word in text for word in exposure_words):
            suspicious_points.append('使用曝光体表述，制造悬念')
        
        # 检测健康危害表述
        health_claim_words = ['致癌', '有毒', '致命', '危害健康', '导致疾病', '引发癌症']
        if any(word in text for word in health_claim_words):
            suspicious_points.append('涉及健康危害类夸张表述')
        
        # 检测数字使用
        if re.search(r'\d+%|\d+倍|\d+例|\d+人', text):
            suspicious_points.append('使用具体数字增强说服力')
        
        # 检测模糊来源引用
        if re.search(r'专家|研究表明|据报道|权威人士', text):
            suspicious_points.append('引用模糊来源或未具名专家')
        
        return suspicious_points

    def _rule_based_extract(self, text: str) -> Dict[str, Any]:
        """
        基于规则的信息抽取
        
        Args:
            text: 输入文本
            
        Returns:
            抽取结果字典
        """
        return {
            "core_statement": self._extract_core_statement(text),
            "subject": self._extract_subjects(text),
            "time": self._extract_time(text),
            "location": self._extract_location(text),
            "source": self._extract_source(text),
            "suspicious_points": self._detect_suspicious_points(text)
        }

    def extract(self, text: str) -> Dict[str, Any]:
        """
        执行信息抽取
        
        优先使用LLM进行智能抽取，失败时回退到规则引擎
        
        Args:
            text: 待抽取的文本
            
        Returns:
            抽取结果字典
            
        输出字段说明:
            core_statement: 需要验证的核心事实声明
            subject: 涉及的主体（人物、机构、产品、事件）
            time: 提及时间
            location: 提及地点
            source: 信息来源（官方媒体/自媒体/网传/未知）
            suspicious_points: 可疑点列表
            mode: 抽取模式（api/rule/error）
        """
        try:
            # 优先使用LLM进行智能抽取
            if self.llm:
                try:
                    prompt = self.PROMPT_TEMPLATE.format(text=text)
                    result = self.llm.invoke(prompt)
                    
                    # 提取JSON结果
                    json_start = result.find('{')
                    json_end = result.rfind('}')
                    if json_start != -1 and json_end != -1:
                        json_str = result[json_start:json_end+1]
                        json_result = json.loads(json_str)
                    else:
                        json_result = json.loads(result)

                    # 确保所有必填字段存在
                    required_fields = ["core_statement", "subject", "time", "location", "source", "suspicious_points"]
                    for field in required_fields:
                        if field not in json_result:
                            json_result[field] = "无" if field != "suspicious_points" else []
                    json_result["mode"] = "api"
                    return json_result
                except Exception as e:
                    print(f"LLM调用失败，回退到规则引擎: {str(e)}")
                    pass

            # 使用规则引擎进行抽取
            result = self._rule_based_extract(text)
            result["mode"] = "rule"
            return result
        except Exception as e:
            # 处理异常情况
            return {
                "core_statement": text[:100] + "..." if len(text) > 100 else text,
                "subject": "未知",
                "time": "无",
                "location": "无",
                "source": "未知",
                "suspicious_points": [f"抽取异常: {str(e)}"],
                "mode": "error"
            }