"""
网络谣言辨识与事实核查智能助手
Python + Streamlit
"""

import streamlit as st
import time
from datetime import datetime
from pathlib import Path
import sys

sys_path = str(Path(__file__).parent)
sys.path.insert(0, sys_path)

from modules import (
    RumorRiskClassifier,
    InformationExtractor,
    FactChecker,
    ContentClassifier,
    ReportGenerator,
    FileProcessor
)
from llm_config import LLMManager, LLMConfig, LLMProvider


st.set_page_config(
    page_title="谣言止于智者",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)


def get_custom_css():
    return """
    <style>
    :root {
        --primary: #165DFF;
        --primary-light: #E6F4FF;
        --bg-page: #F0F7FF;
        --bg-card: #FFFFFF;
        --text-title: #1D2129;
        --text-body: #4E5969;
        --text-hint: #86909C;
        --border: rgba(22, 93, 255, 0.15);
        --border-light: rgba(22, 93, 255, 0.08);
        --shadow: 0 2px 12px rgba(22, 93, 255, 0.08);
        --shadow-hover: 0 4px 20px rgba(22, 93, 255, 0.15);
        --radius: 10px;
    }
    .stApp { background: var(--bg-page); }
    .navbar {
        position: fixed; top: 0; left: 0; right: 0; height: 64px;
        background: var(--bg-card); border-bottom: 1px solid var(--border);
        display: flex; align-items: center; justify-content: center;
        z-index: 1000; box-shadow: 0 2px 8px rgba(22, 93, 255, 0.04);
    }
    .navbar-inner {
        max-width: 1200px; width: 100%; display: flex;
        align-items: center; justify-content: space-between; padding: 0 24px;
    }
    .navbar-logo {
        font-size: 1.25rem; font-weight: 700; color: var(--primary);
        display: flex; align-items: center; gap: 8px;
    }
    .main-container {
        max-width: 1000px; margin: 84px auto 40px; padding: 0 24px;
    }
    .card {
        background: var(--bg-card); border-radius: var(--radius);
        padding: 24px; box-shadow: var(--shadow); border: 1px solid var(--border);
        margin-bottom: 20px;
    }
    .module-card {
        background: var(--bg-card); border-radius: var(--radius);
        padding: 20px; box-shadow: var(--shadow); 
        border: 1px solid var(--border);
        border-left: 4px solid var(--primary);
        margin-bottom: 20px;
        transition: box-shadow 0.3s ease, transform 0.3s ease;
    }
    .module-card:hover {
        box-shadow: var(--shadow-hover);
        transform: translateY(-2px);
    }
    .card-title {
        font-size: 1.05rem; font-weight: 700; color: var(--text-title);
        margin-bottom: 18px; display: flex; align-items: center; gap: 8px;
    }
    .metric-card {
        background: linear-gradient(135deg, var(--primary-light), #ffffff);
        border-radius: var(--radius);
        padding: 18px; text-align: center;
        border: 1px solid var(--border);
        transition: all 0.3s ease;
    }
    .metric-card:hover {
        background: linear-gradient(135deg, var(--primary-light), var(--bg-page));
        border-color: var(--primary);
        transform: translateY(-3px);
        box-shadow: var(--shadow);
    }
    .metric-value {
        font-size: 1.4rem; font-weight: 700; color: var(--primary);
    }
    .metric-label {
        font-size: 0.78rem; color: var(--text-hint); margin-top: 6px;
        font-weight: 500;
    }
    .data-card {
        background: linear-gradient(135deg, #f8fcff, #ffffff);
        border-radius: var(--radius);
        padding: 16px; border: 1px solid var(--border);
        margin-bottom: 14px;
        transition: all 0.3s ease;
    }
    .data-card:hover {
        background: linear-gradient(135deg, var(--primary-light), #ffffff);
        border-color: var(--primary);
        transform: translateY(-2px);
        box-shadow: var(--shadow);
    }
    .data-label {
        font-size: 0.78rem; color: var(--primary);
        margin-bottom: 8px; font-weight: 700;
        display: flex; align-items: center; gap: 6px;
    }
    .data-content {
        color: var(--text-title); font-size: 0.95rem;
        line-height: 1.6; font-weight: 500;
    }
    .history-item {
        background: var(--bg-page); border-radius: var(--radius);
        padding: 16px; margin-bottom: 12px; border-left: 3px solid var(--primary);
    }
    .risk-high { border-left-color: #F53F3F; }
    .risk-medium { border-left-color: #FF7D00; }
    .risk-low { border-left-color: #00B42A; }
    .risk-extreme { border-left-color: #F53F3F; }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
    .stTextArea textarea {
        border: 1px solid var(--border);
        border-radius: var(--radius);
    }
    .stButton>button {
        border-radius: var(--radius);
    }
    </style>
    """


def init_session_state():
    defaults = {
        'current_page': '首页',
        'is_processing': False,
        'risk_result': None,
        'extract_result': None,
        'fact_result': None,
        'content_result': None,
        'final_report': None,
        'llm_manager': LLMManager(),
        'llm_configured': False,
        'check_history': [],
        'nav_clicked': None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def navigate_to(page_name):
    st.session_state.current_page = page_name
    st.rerun()


def render_navbar():
    st.markdown("""
    <div class="navbar">
        <div class="navbar-inner">
            <div class="navbar-logo">
                <span>🔍</span>
                <span>谣言止于智者</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    cols = st.columns([1, 1, 1, 1, 1, 4])
    pages = ['首页', '事实核查', '历史记录', '系统设置', '使用指南']

    for i, page in enumerate(pages):
        with cols[i]:
            is_active = st.session_state.current_page == page
            if is_active:
                st.markdown(f"""
                <div style="background: var(--primary); color: white; padding: 8px 16px;
                            border-radius: 6px; text-align: center; font-weight: 500;">
                    {page}
                </div>
                """, unsafe_allow_html=True)
            else:
                if st.button(page, key=f"nav_{page}", use_container_width=True):
                    navigate_to(page)


def render_home_page():
    st.markdown("""
    <div class="card" style="text-align: center; padding: 48px 24px;">
        <h1 style="font-size: 2rem; color: var(--text-title); margin-bottom: 16px;">
            🔍 谣言止于智者
        </h1>
        <p style="font-size: 1.1rem; color: var(--text-body); margin-bottom: 32px;">
            基于人工智能技术，智能识别网络谣言，提供权威事实核查
        </p>
        <div style="display: flex; justify-content: center; gap: 48px; flex-wrap: wrap;">
            <div style="text-align: center;">
                <div style="font-size: 2.5rem; margin-bottom: 8px;">📊</div>
                <div style="font-weight: 600; color: var(--text-title);">智能分级</div>
                <div style="font-size: 0.85rem; color: var(--text-hint);">四级风险评估</div>
            </div>
            <div style="text-align: center;">
                <div style="font-size: 2.5rem; margin-bottom: 8px;">🔎</div>
                <div style="font-weight: 600; color: var(--text-title);">多源核验</div>
                <div style="font-size: 0.85rem; color: var(--text-hint);">权威信息比对</div>
            </div>
            <div style="text-align: center;">
                <div style="font-size: 2.5rem; margin-bottom: 8px;">📝</div>
                <div style="font-weight: 600; color: var(--text-title);">报告生成</div>
                <div style="font-size: 0.85rem; color: var(--text-hint);">企业级标准输出</div>
            </div>
            <div style="text-align: center;">
                <div style="font-size: 2.5rem; margin-bottom: 8px;">🔒</div>
                <div style="font-weight: 600; color: var(--text-title);">隐私保护</div>
                <div style="font-size: 0.85rem; color: var(--text-hint);">本地化处理</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">🚀 快速开始</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.info("**步骤 1** - 点击导航栏「事实核查」进入核查页面")
        st.info("**步骤 3** - 查看核查结果、可信度评分和详细分析")
    with col2:
        st.info("**步骤 2** - 输入待核查的网络文本，点击「开始核查」")
        st.info("**步骤 4** - 下载完整报告或查看历史记录")

    st.markdown('</div>', unsafe_allow_html=True)


def render_fact_check_page():
    input_text = ""
    uploaded_file = None
    
    # 大卡片1：输入区域
    with st.container():
        st.markdown(f'''
        <div style="background: #FFFFFF; border-radius: 16px; padding: 24px; box-shadow: 0 6px 24px rgba(0, 0, 0, 0.04); border: 1px solid #F0F0F0; margin-bottom: 20px;">
            <div style="display: flex; align-items: center; margin-bottom: 20px;">
                <span style="font-size: 1.3rem; margin-right: 10px;">📝</span>
                <h2 style="font-size: 1.1rem; font-weight: 600; color: #1D2129; margin: 0;">输入待核查内容</h2>
            </div>
        </div>
        ''', unsafe_allow_html=True)
        
        # 小卡片1：输入方式选择
        st.markdown(f'''
        <div style="background: #F8FAFC; border-radius: 12px; padding: 20px; margin-bottom: 16px;">
        </div>
        ''', unsafe_allow_html=True)
        
        input_mode = st.radio("选择输入方式", ["📝 直接输入文本", "📁 上传文件"], horizontal=True)
        
        if input_mode == "📝 直接输入文本":
            # 小卡片2：文本输入框
            st.markdown(f'''
            <div style="background: #FFFFFF; border-radius: 12px; padding: 16px; box-shadow: 0 2px 12px rgba(0, 0, 0, 0.03); border: 1px solid #E8E8E8; margin-bottom: 16px;">
            </div>
            ''', unsafe_allow_html=True)
            input_text = st.text_area(
                "",
                height=140,
                key="input_text_widget",
                placeholder="请输入需要核查的网络文本内容（谣言、新闻、社交媒体帖子等）..."
            )
            uploaded_file = None
        else:
            # 小卡片2：文件上传
            st.markdown(f'''
            <div style="background: #FFFFFF; border-radius: 12px; padding: 20px; box-shadow: 0 2px 12px rgba(0, 0, 0, 0.03); border: 1px solid #E8E8E8; margin-bottom: 16px;">
                <div style="color: #1D2129; font-weight: 600; margin-bottom: 12px;">📋 支持的文件格式</div>
                <div style="color: #4E5969; font-size: 0.9rem; margin-bottom: 4px;">
                    📄 Word文档 (.docx) | 📚 PDF文档 (.pdf) | 🖼️ 图片 (.png, .jpg, .jpeg) | 📝 文本文件 (.txt)
                </div>
                <div style="color: #86909C; font-size: 0.8rem;">
                    ⚠️ 文件大小限制：20MB
                </div>
            </div>
            ''', unsafe_allow_html=True)
            
            uploaded_file = st.file_uploader(
                "",
                type=['docx', 'pdf', 'png', 'jpg', 'jpeg', 'txt'],
                label_visibility="collapsed"
            )
            
            if uploaded_file:
                # 小卡片3：文件信息
                st.markdown(f'''
                <div style="background: #E6F4FF; border-radius: 12px; padding: 16px; border: 1px solid #B8D4FF; margin-bottom: 16px;">
                    <div style="display: flex; align-items: center; margin-bottom: 10px;">
                        <span style="font-size: 1rem; margin-right: 8px;">📄</span>
                        <span style="font-weight: 600; color: #165DFF;">文件信息</span>
                    </div>
                    <div style="display: grid; grid-template-columns: 100px 1fr; gap: 6px; font-size: 0.85rem;">
                        <div style="color: #86909C;">文件名：</div>
                        <div style="color: #1D2129;">{uploaded_file.name}</div>
                        <div style="color: #86909C;">文件大小：</div>
                        <div style="color: #1D2129;">{uploaded_file.size / 1024 / 1024:.2f} MB</div>
                        <div style="color: #86909C;">文件类型：</div>
                        <div style="color: #1D2129;">{uploaded_file.type}</div>
                    </div>
                </div>
                ''', unsafe_allow_html=True)
                
                if st.button("🔄 提取文件内容", key="process_file_btn", use_container_width=True):
                    with st.spinner("正在读取文件..."):
                        processor = FileProcessor()
                        success, content, message = processor.process_file(uploaded_file)
                        
                        if success:
                            st.success(message)
                            input_text = content
                            st.session_state.input_text_widget = content
                            st.session_state.file_content = content
                            st.rerun()
                        else:
                            st.error(message)
                            input_text = ""
            
            if 'file_content' in st.session_state:
                st.success("✅ 文件内容已提取，点击「开始核查」进行分析")
                input_text = st.session_state.file_content
        
        # 小卡片4：操作按钮
        st.markdown(f'''
        <div style="background: #F8FAFC; border-radius: 12px; padding: 16px;">
        </div>
        ''', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            start_clicked = st.button("🔍 开始核查", type="primary", use_container_width=True)
        
        with col2:
            clear_clicked = st.button("🗑️ 清空", use_container_width=True)
        
        with col3:
            sample_clicked = st.button("📋 示例", use_container_width=True)
        
        if sample_clicked:
            st.session_state.sample_text = "紧急提醒！专家称隔夜菜含有大量亚硝酸盐，吃了会致癌！尤其是菠菜和豆腐千万不能一起吃，会形成结石！大家赶紧转发提醒家人！"
            st.rerun()
        
        if clear_clicked:
            st.session_state.risk_result = None
            st.session_state.extract_result = None
            st.session_state.fact_result = None
            st.session_state.content_result = None
            st.session_state.final_report = None
            st.session_state.processing_text = None
            # 删除session state键而不是直接赋值，避免Streamlit API错误
            if 'input_text_widget' in st.session_state:
                del st.session_state['input_text_widget']
            st.session_state.file_content = None
            st.rerun()
        
        if 'sample_text' in st.session_state:
            input_text = st.session_state.sample_text
            st.session_state.input_text_widget = input_text
            st.success("已加载示例文本，点击「开始核查」开始分析")
            del st.session_state.sample_text
    
    if start_clicked and input_text:
        st.session_state.is_processing = True
        st.session_state.processing_text = input_text
        st.rerun()

    if st.session_state.is_processing and st.session_state.get('processing_text'):
        input_text = st.session_state.processing_text

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">⏳ 核查进度</div>', unsafe_allow_html=True)

        progress_bar = st.progress(0)
        status_area = st.empty()
        
        # 获取LLM实例（可能为None）
        llm = st.session_state.llm_manager.get_llm()
        
        if llm:
            status_area.info(f"🔄 已加载AI模型: {st.session_state.llm_manager.config.model_name}")
        else:
            status_area.info("🔄 使用本地规则引擎进行核查")

        try:
            status_area.info("🔄 正在进行风险分级...")
            progress_bar.progress(0.2)
            classifier = RumorRiskClassifier(llm)
            st.session_state.risk_result = classifier.classify(input_text)
            time.sleep(0.3)

            status_area.info("🔄 正在抽取关键信息...")
            progress_bar.progress(0.4)
            clean_text = st.session_state.risk_result.get('clean_text', input_text)
            extractor = InformationExtractor(llm)
            st.session_state.extract_result = extractor.extract(clean_text)
            time.sleep(0.3)

            status_area.info("🔄 正在进行事实核查...")
            progress_bar.progress(0.6)
            checker = FactChecker(llm)
            core_statement = st.session_state.extract_result.get('core_statement', '')
            subject = st.session_state.extract_result.get('subject', '')
            risk_level = st.session_state.risk_result.get('risk_level', '')
            st.session_state.fact_result = checker.check(core_statement, subject, risk_level)
            time.sleep(0.3)

            status_area.info("🔄 正在进行内容分类...")
            progress_bar.progress(0.8)
            content_classifier = ContentClassifier(llm)
            st.session_state.content_result = content_classifier.classify(clean_text)
            time.sleep(0.3)

            status_area.info("🔄 正在生成报告...")
            progress_bar.progress(1.0)
            report_gen = ReportGenerator()
            st.session_state.final_report = report_gen.generate(
                st.session_state.risk_result,
                st.session_state.extract_result,
                st.session_state.fact_result,
                st.session_state.content_result
            )

            history_item = {
                'text': input_text[:80] + '...' if len(input_text) > 80 else input_text,
                'time': datetime.now().strftime('%Y-%m-%d %H:%M'),
                'risk_level': st.session_state.risk_result.get('risk_level', '未知'),
                'confidence': st.session_state.risk_result.get('confidence', 0)
            }
            st.session_state.check_history.insert(0, history_item)

            # 显示使用的模式
            mode = st.session_state.risk_result.get('mode', 'unknown')
            if mode == 'api':
                status_area.success("✅ 核查完成！（使用AI模型）")
            else:
                status_area.success("✅ 核查完成！（使用规则引擎）")
                
            st.session_state.is_processing = False
            time.sleep(1.5)
            st.rerun()

        except Exception as e:
            status_area.error(f"核查过程出错: {str(e)}")
            st.session_state.is_processing = False

        st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.risk_result:
        result = st.session_state.risk_result
        risk_level = result.get('risk_level', '未知')
        confidence = result.get('confidence', 0)

        level_colors = {'低风险': '#00B42A', '中风险': '#FF7D00', '高风险': '#F53F3F', '极高风险': '#F53F3F'}
        level_emojis = {'低风险': '🟢', '中风险': '🟡', '高风险': '🟠', '极高风险': '🔴'}
        border_color = level_colors.get(risk_level, '#165DFF')

        # 大卡片2：核查结果概览
        st.markdown(f'''
        <div style="background: #FFFFFF; border-radius: 16px; padding: 24px; box-shadow: 0 6px 24px rgba(0, 0, 0, 0.04); border: 1px solid #F0F0F0; margin-bottom: 20px;">
            <div style="display: flex; align-items: center; margin-bottom: 20px;">
                <span style="font-size: 1.3rem; margin-right: 10px;">📊</span>
                <h2 style="font-size: 1.1rem; font-weight: 600; color: #1D2129; margin: 0;">核查结果概览</h2>
            </div>
        ''', unsafe_allow_html=True)

        # 四个小卡片：风险等级、可信度、结论、分析模式
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown(f'''
            <div style="background: {level_colors.get(risk_level, '#E8E8E8')}15; border-radius: 12px; padding: 16px; text-align: center; border: 1px solid {level_colors.get(risk_level, '#E8E8E8')}30;">
                <div style="font-size: 2rem; margin-bottom: 8px;">{level_emojis.get(risk_level, "⚪")}</div>
                <div style="color: {level_colors.get(risk_level, '#86909C')}; font-weight: 600; font-size: 0.9rem;">{risk_level}</div>
            </div>
            ''', unsafe_allow_html=True)

        with col2:
            # 根据风险等级计算合理的可信度分数（高风险=低可信度，低风险=高可信度）
            if risk_level == '极高风险':
                display_confidence = max(5, confidence * 20)
                conf_color = '#F53F3F'
            elif risk_level == '高风险':
                display_confidence = max(15, confidence * 40)
                conf_color = '#F53F3F'
            elif risk_level == '中风险':
                display_confidence = min(65, confidence * 70 + 30)
                conf_color = '#FF7D00'
            elif risk_level == '低风险':
                display_confidence = min(95, confidence * 100)
                conf_color = '#00B42A'
            else:
                display_confidence = confidence * 100
                conf_color = '#86909C'
            
            st.markdown(f'''
            <div style="background: {conf_color}15; border-radius: 12px; padding: 16px; text-align: center; border: 1px solid {conf_color}30;">
                <div style="color: {conf_color}; font-size: 1.8rem; font-weight: 700; margin-bottom: 8px;">{display_confidence:.0f}%</div>
                <div style="color: #4E5969; font-size: 0.85rem;">可信度评分</div>
            </div>
            ''', unsafe_allow_html=True)

        with col3:
            fact_str = str(st.session_state.fact_result or '')
            if '虚假' in fact_str:
                conclusion = "虚假"
                concl_color = '#F53F3F'
            elif '真实' in fact_str and '部分真实' not in fact_str:
                conclusion = "真实"
                concl_color = '#00B42A'
            elif '部分真实' in fact_str:
                conclusion = "部分真实"
                concl_color = '#FF7D00'
            elif '存疑' in fact_str:
                conclusion = "存疑"
                concl_color = '#FF7D00'
            elif '无法' in fact_str:
                conclusion = "无法核实"
                concl_color = '#86909C'
            else:
                conclusion = "无法核实"
                concl_color = '#86909C'
            st.markdown(f'''
            <div style="background: {concl_color}15; border-radius: 12px; padding: 16px; text-align: center; border: 1px solid {concl_color}30;">
                <div style="color: {concl_color}; font-size: 1.1rem; font-weight: 600; margin-bottom: 8px;">{conclusion}</div>
                <div style="color: #4E5969; font-size: 0.85rem;">核查结论</div>
            </div>
            ''', unsafe_allow_html=True)

        with col4:
            mode_str = result.get('mode', 'rule')
            mode = "API模式" if mode_str == 'api' else "规则引擎"
            mode_color = '#165DFF' if mode_str == 'api' else '#86909C'
            st.markdown(f'''
            <div style="background: {mode_color}15; border-radius: 12px; padding: 16px; text-align: center; border: 1px solid {mode_color}30;">
                <div style="color: {mode_color}; font-size: 0.95rem; font-weight: 600; margin-bottom: 8px;">{mode}</div>
                <div style="color: #4E5969; font-size: 0.85rem;">分析模式</div>
            </div>
            ''', unsafe_allow_html=True)

        # 关闭大卡片2
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 风险原因和处理建议放在同一行的两个悬浮卡片中
        col_risk, col_suggest = st.columns(2)
        
        with col_risk:
            risk_reason = result.get("risk_reason", "")
            reason_lines = [line.strip() for line in risk_reason.split('；') if line.strip()]
            if reason_lines:
                reason_html = '<ol style="margin: 0; padding-left: 20px; line-height: 1.7;">'
                for i, line in enumerate(reason_lines, 1):
                    reason_html += f'<li style="margin-bottom: 8px; font-size: 0.88rem; color: #4E5969;">{line}</li>'
                reason_html += '</ol>'
            else:
                reason_html = '<div style="color: #86909C; font-size: 0.9rem;">暂无风险原因分析</div>'
            
            st.markdown(f'''
            <div style="background: #FFFFFF; border-radius: 12px; padding: 20px; box-shadow: 0 4px 20px rgba(255, 125, 0, 0.08); border: 1px solid #FFE4C4; transition: all 0.3s ease; hover: box-shadow 0 6px 24px rgba(255, 125, 0, 0.12);">
                <div style="display: flex; align-items: center; margin-bottom: 14px;">
                    <span style="font-size: 1.1rem; margin-right: 8px;">⚠️</span>
                    <span style="font-weight: 600; color: #FF7D00; font-size: 0.95rem;">风险原因分析</span>
                </div>
                {reason_html}
            </div>
            ''', unsafe_allow_html=True)
        
        with col_suggest:
            handle_suggestion = result.get("handle_suggestion", "")
            suggestion_lines = [line.strip() for line in handle_suggestion.split('；') if line.strip()]
            if suggestion_lines:
                suggestion_html = '<ol style="margin: 0; padding-left: 20px; line-height: 1.7;">'
                for i, line in enumerate(suggestion_lines, 1):
                    suggestion_html += f'<li style="margin-bottom: 8px; font-size: 0.88rem; color: #4E5969;">{line}</li>'
                suggestion_html += '</ol>'
            else:
                suggestion_html = '<div style="color: #86909C; font-size: 0.9rem;">暂无处理建议</div>'
            
            st.markdown(f'''
            <div style="background: #FFFFFF; border-radius: 12px; padding: 20px; box-shadow: 0 4px 20px rgba(22, 93, 255, 0.08); border: 1px solid #B8D4FF; transition: all 0.3s ease; hover: box-shadow 0 6px 24px rgba(22, 93, 255, 0.12);">
                <div style="display: flex; align-items: center; margin-bottom: 14px;">
                    <span style="font-size: 1.1rem; margin-right: 8px;">💡</span>
                    <span style="font-weight: 600; color: #165DFF; font-size: 0.95rem;">处理建议</span>
                </div>
                {suggestion_html}
            </div>
            ''', unsafe_allow_html=True)

    if st.session_state.extract_result:
        result = st.session_state.extract_result

        st.markdown('''
        <div class="module-card">
            <div class="card-title">📋 关键信息抽取</div>
        </div>
        ''', unsafe_allow_html=True)

        # 悬浮卡片式布局
        col_main, col_sub = st.columns([2, 1])
        
        with col_main:
            st.markdown(f'''
            <div style="background: #FFFFFF; border-radius: 12px; padding: 20px; box-shadow: 0 4px 20px rgba(22, 93, 255, 0.06); border: 1px solid #E8F0FE; transition: all 0.3s ease;">
                <div style="display: flex; align-items: center; margin-bottom: 12px;">
                    <span style="font-size: 1rem; margin-right: 8px;">🎯</span>
                    <span style="font-weight: 600; color: #165DFF; font-size: 0.9rem;">核心声明</span>
                </div>
                <div style="color: #4E5969; font-size: 0.9rem; line-height: 1.6;">{result.get("core_statement", "无")}</div>
            </div>
            ''', unsafe_allow_html=True)
        
        with col_sub:
            st.markdown(f'''
            <div style="background: #FFFFFF; border-radius: 12px; padding: 20px; box-shadow: 0 4px 20px rgba(22, 93, 255, 0.06); border: 1px solid #E8F0FE; transition: all 0.3s ease;">
                <div style="display: flex; align-items: center; margin-bottom: 12px;">
                    <span style="font-size: 1rem; margin-right: 8px;">👥</span>
                    <span style="font-weight: 600; color: #165DFF; font-size: 0.9rem;">涉及主体</span>
                </div>
                <div style="color: #4E5969; font-size: 0.85rem; line-height: 1.5;">{result.get("subject", "无")}</div>
            </div>
            ''', unsafe_allow_html=True)
        
        # 时间、地点、来源一行显示
        col_time, col_loc, col_src = st.columns(3)
        
        with col_time:
            st.markdown(f'''
            <div style="background: #FFFFFF; border-radius: 10px; padding: 16px; box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04); border: 1px solid #F0F0F0;">
                <div style="text-align: center;">
                    <div style="font-size: 1.2rem; margin-bottom: 6px;">🕐</div>
                    <div style="color: #86909C; font-size: 0.75rem; margin-bottom: 4px;">时间</div>
                    <div style="color: #4E5969; font-size: 0.85rem; font-weight: 500;">{result.get("time", "无")}</div>
                </div>
            </div>
            ''', unsafe_allow_html=True)
        
        with col_loc:
            st.markdown(f'''
            <div style="background: #FFFFFF; border-radius: 10px; padding: 16px; box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04); border: 1px solid #F0F0F0;">
                <div style="text-align: center;">
                    <div style="font-size: 1.2rem; margin-bottom: 6px;">📍</div>
                    <div style="color: #86909C; font-size: 0.75rem; margin-bottom: 4px;">地点</div>
                    <div style="color: #4E5969; font-size: 0.85rem; font-weight: 500;">{result.get("location", "无")}</div>
                </div>
            </div>
            ''', unsafe_allow_html=True)
        
        with col_src:
            st.markdown(f'''
            <div style="background: #FFFFFF; border-radius: 10px; padding: 16px; box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04); border: 1px solid #F0F0F0;">
                <div style="text-align: center;">
                    <div style="font-size: 1.2rem; margin-bottom: 6px;">📰</div>
                    <div style="color: #86909C; font-size: 0.75rem; margin-bottom: 4px;">来源</div>
                    <div style="color: #4E5969; font-size: 0.85rem; font-weight: 500;">{result.get("source", "未知")}</div>
                </div>
            </div>
            ''', unsafe_allow_html=True)
        
        # 可疑点
        if result.get('suspicious_points'):
            points_html = ''.join([f'<div style="margin-bottom: 6px; font-size: 0.85rem; color: #4E5969;">• {p}</div>' for p in result['suspicious_points']])
            st.markdown(f'''
            <div style="background: #FFFFFF; border-radius: 12px; padding: 20px; box-shadow: 0 4px 20px rgba(255, 125, 0, 0.06); border: 1px solid #FFE4C4; margin-top: 12px;">
                <div style="display: flex; align-items: center; margin-bottom: 14px;">
                    <span style="font-size: 1rem; margin-right: 8px;">⚠️</span>
                    <span style="font-weight: 600; color: #FF7D00; font-size: 0.9rem;">可疑点</span>
                </div>
                {points_html}
            </div>
            ''', unsafe_allow_html=True)

    if st.session_state.fact_result:
        # 默认折叠事实核查详情，只显示下载链接和展开按钮
        with st.expander("📋 事实核查报告（点击展开/收起）", expanded=False):
            st.markdown('''
            <div class="module-card">
                <div class="card-title">🔍 事实核查详情</div>
            </div>
            ''', unsafe_allow_html=True)
            st.markdown(st.session_state.fact_result, unsafe_allow_html=True)

    if st.session_state.content_result:
        result = st.session_state.content_result
        
        # 默认折叠内容属性分析
        with st.expander("📊 内容属性分析（点击展开/收起）", expanded=False):
            st.markdown('''
            <div class="module-card">
                <div class="card-title">📝 内容属性分析</div>
            </div>
            ''', unsafe_allow_html=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f'''
                <div class="metric-card">
                    <div class="metric-value">{result.get("overall_tendency", "未知")}</div>
                    <div class="metric-label">舆情倾向</div>
                </div>
                ''', unsafe_allow_html=True)
            with col2:
                st.markdown(f'''
                <div class="metric-card">
                    <div class="metric-value">{result.get("risk_warning", "未知")}</div>
                    <div class="metric-label">风险提示</div>
                </div>
                ''', unsafe_allow_html=True)
            with col3:
                st.markdown(f'''
                <div class="metric-card">
                    <div class="metric-value">{result.get("risk_score", 50)}</div>
                    <div class="metric-label">风险评分</div>
                </div>
                ''', unsafe_allow_html=True)

            if result.get('category_ratio'):
                st.markdown('''
                <div style="margin-top: 16px; padding: 14px; background: var(--bg-page); border-radius: 10px; border: 1px solid var(--border);">
                    <span style="color: var(--text-title); font-weight: 700; font-size: 0.9rem;">📊 内容占比分析</span>
                ''', unsafe_allow_html=True)
                st.bar_chart(result['category_ratio'])
                st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.final_report:
        # 初始化报告生成器
        report_generator = ReportGenerator()
        
        # 生成带时间戳的文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        md_filename = f"谣言核查报告_{timestamp}.md"
        docx_filename = f"谣言核查报告_{timestamp}.docx"
        txt_filename = f"谣言核查报告_{timestamp}.txt"
        
        # 下载按钮始终可见，不折叠
        st.markdown('''
        <div class="module-card">
            <div class="card-title">📄 完整核查报告</div>
        </div>
        ''', unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 1, 4])
        with col1:
            st.download_button(
                "📥 Markdown",
                data=st.session_state.final_report,
                file_name=md_filename,
                mime="text/markdown",
                use_container_width=True
            )
        with col2:
            # 生成docx报告
            try:
                docx_data = report_generator.generate_docx(
                    st.session_state.risk_result,
                    st.session_state.extract_result,
                    st.session_state.fact_result,
                    st.session_state.content_result
                )
                st.download_button(
                    "📄 Word文档",
                    data=docx_data,
                    file_name=docx_filename,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )
            except Exception as e:
                # 打印错误信息到控制台用于调试
                print(f"docx生成错误: {type(e).__name__}: {str(e)}")
                st.download_button(
                    "📄 Word文档",
                    data=st.session_state.final_report,
                    file_name=txt_filename,
                    mime="text/plain",
                    use_container_width=True,
                    disabled=True,
                    help=f"生成失败: {type(e).__name__}: {str(e)[:30]}..."
                )
        with col3:
            st.success("报告已生成完毕，可下载保存")

        # 报告内容默认折叠
        with st.expander("📖 查看完整报告内容", expanded=False):
            st.markdown('---')
            st.markdown(st.session_state.final_report, unsafe_allow_html=True)


def render_history_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📜 核查历史记录</div>', unsafe_allow_html=True)

    if not st.session_state.check_history:
        st.info("暂无历史记录，请先进行事实核查")
    else:
        col1, col2 = st.columns([1, 5])
        with col1:
            st.metric("总记录数", len(st.session_state.check_history))
        with col2:
            if st.button("🗑️ 清空全部历史", use_container_width=True):
                st.session_state.check_history = []
                st.rerun()

        st.markdown('---')

        for i, item in enumerate(st.session_state.check_history):
            level_colors = {'低风险': '#00B42A', '中风险': '#FF7D00', '高风险': '#F53F3F', '极高风险': '#F53F3F', '未知': '#86909C'}
            color = level_colors.get(item.get('risk_level', '未知'), '#86909C')

            st.markdown(f'''
            <div class="history-item" style="border-left-color: {color};">
                <div style="color: var(--text-title); margin-bottom: 8px;">{item['text']}</div>
                <div style="font-size: 0.75rem; color: var(--text-hint);">
                    <span>🕐 {item['time']}</span>
                    <span style="margin-left: 16px;">📊 {item['risk_level']}</span>
                    <span style="margin-left: 16px;">📈 可信度 {item['confidence'] * 100:.0f}%</span>
                </div>
            </div>
            ''', unsafe_allow_html=True)

            col_view, col_del = st.columns([6, 1])
            with col_view:
                if st.button(f"查看详情", key=f"view_{i}", use_container_width=True):
                    navigate_to('事实核查')
            with col_del:
                if st.button(f"删除", key=f"del_{i}", use_container_width=True):
                    st.session_state.check_history.pop(i)
                    st.rerun()

            st.markdown('<div style="margin-bottom: 8px;"></div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def render_settings_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">⚙️ 系统设置</div>', unsafe_allow_html=True)

    # 初始化设置状态
    if 'settings_provider' not in st.session_state:
        st.session_state.settings_provider = "不使用API（本地规则引擎）"
    if 'settings_api_key' not in st.session_state:
        st.session_state.settings_api_key = ""
    if 'settings_model' not in st.session_state:
        st.session_state.settings_model = "gpt-3.5-turbo"
    if 'settings_temperature' not in st.session_state:
        st.session_state.settings_temperature = 0.1

    with st.expander("🤖 AI模型配置", expanded=True):
        provider_options = {
            "不使用API（本地规则引擎）": None,
            "ChatGPT (OpenAI)": LLMProvider.OPENAI,
            "阿里云通义千问": LLMProvider.DASHSCOPE,
            "百度豆包": LLMProvider.DOUBAO,
            "DeepSeek": LLMProvider.DEEPSEEK,
            "Google Gemini": LLMProvider.GEMINI,
            "Anthropic Claude": LLMProvider.CLAUDE,
            "智谱AI (GLM)": LLMProvider.ZHIPU,
            "讯飞星火": LLMProvider.SPARK,
        }

        # 使用session state保存选择
        selected = st.selectbox(
            "选择API提供商", 
            list(provider_options.keys()), 
            index=list(provider_options.keys()).index(st.session_state.settings_provider) if st.session_state.settings_provider in provider_options else 0,
            key="provider_select"
        )
        st.session_state.settings_provider = selected

        if selected != "不使用API（本地规则引擎）":
            provider = provider_options[selected]
            info = LLMManager.PROVIDER_CONFIGS.get(provider, {})

            col1, col2 = st.columns(2)
            with col1:
                api_key = st.text_input(
                    "API密钥", 
                    type="password", 
                    placeholder="输入您的API密钥",
                    value=st.session_state.settings_api_key,
                    key="api_key_input"
                )
                st.session_state.settings_api_key = api_key
            with col2:
                models = info.get("models", ["gpt-3.5-turbo"])
                model_index = models.index(st.session_state.settings_model) if st.session_state.settings_model in models else 0
                model = st.selectbox(
                    "选择模型", 
                    models,
                    index=model_index,
                    key="model_select"
                )
                st.session_state.settings_model = model

            temperature = st.slider(
                "温度参数", 
                0.0, 1.0, 
                st.session_state.settings_temperature, 
                0.1,
                key="temp_slider"
            )
            st.session_state.settings_temperature = temperature

            col_save, col_test = st.columns(2)
            with col_save:
                if st.button("✅ 保存配置", use_container_width=True):
                    config = LLMConfig()
                    config.provider = provider
                    config.api_key = api_key
                    config.model_name = model
                    config.temperature = temperature

                    st.session_state.llm_manager = LLMManager(config)

                    if st.session_state.llm_manager.is_available():
                        st.success(f"✅ {selected} 配置保存成功！")
                        st.session_state.llm_configured = True
                    else:
                        st.warning("⚠️ 请输入有效的API密钥")
                        st.session_state.llm_configured = False
            
            with col_test:
                if st.button("🧪 测试连接", use_container_width=True):
                    if not api_key:
                        st.error("请先输入API密钥")
                    else:
                        try:
                            config = LLMConfig()
                            config.provider = provider
                            config.api_key = api_key
                            config.model_name = model
                            config.temperature = temperature
                            
                            test_manager = LLMManager(config)
                            llm = test_manager.get_llm()
                            if llm:
                                # 简单测试
                                test_result = llm.invoke("你好，请回复'连接正常'")
                                if "连接正常" in test_result or len(test_result) > 0:
                                    st.success("✅ API连接测试成功！")
                                    # 保存配置
                                    st.session_state.llm_manager = test_manager
                                    st.session_state.llm_configured = True
                                else:
                                    st.warning("⚠️ API返回了响应，但内容异常")
                        except Exception as e:
                            st.error(f"❌ 连接测试失败: {str(e)}")
        
        else:
            st.info("使用本地规则引擎进行核查，无需配置API")
            if st.button("🧹 清除API配置", use_container_width=True):
                st.session_state.llm_manager = LLMManager()
                st.session_state.llm_configured = False
                st.session_state.settings_api_key = ""
                st.success("✅ 已清除API配置")

    # 显示当前配置状态
    st.markdown("---")
    if st.session_state.llm_configured and st.session_state.llm_manager.is_available():
        current_provider = st.session_state.llm_manager.config.provider
        provider_name = "未知"
        for name, prov in provider_options.items():
            if prov == current_provider:
                provider_name = name
                break
        
        st.success(f"✅ 当前配置: {provider_name} - {st.session_state.llm_manager.config.model_name}")
    else:
        st.info("💡 未配置API，将使用本地规则引擎")

    with st.expander("🎨 界面设置", expanded=False):
        st.checkbox("启用深色模式（开发中）", disabled=True)
        st.checkbox("显示高级选项", value=False)

    with st.expander("🔧 高级设置", expanded=False):
        st.number_input("最大输入长度", 1000, 10000, 2000, step=500)
        st.number_input("历史记录保留条数", 10, 100, 50, step=10)

    st.markdown('</div>', unsafe_allow_html=True)


def render_guide_page():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📖 使用指南</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="padding: 16px; background: var(--bg-page); border-radius: 8px; margin-bottom: 16px;">
        <div style="font-weight: 600; color: var(--primary); margin-bottom: 8px;">💡 简介</div>
        <div style="color: var(--text-body); line-height: 1.6;">
            网络谣言辨识与事实核查智能助手是一款基于人工智能技术的在线工具，
            能够帮助用户识别网络信息的真伪，提供可信赖的事实核查服务。
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 📋 使用步骤")

    steps = [
        ("1", "进入事实核查页面", "点击导航栏「事实核查」，进入核查功能页面"),
        ("2", "输入待核查文本", "在文本框中输入或粘贴需要核查的网络文本内容"),
        ("3", "点击开始核查", "点击蓝色按钮「开始核查」，系统将自动进行分析"),
        ("4", "查看核查结果", "查看风险等级、可信度评分、核查结论等详细信息"),
        ("5", "下载报告", "点击「下载报告」按钮，保存完整核查报告")
    ]

    for num, title, desc in steps:
        col1, col2 = st.columns([1, 6])
        with col1:
            st.markdown(f"""
            <div style="width: 32px; height: 32px; background: var(--primary); color: white;
                        border-radius: 50%; display: flex; align-items: center; justify-content: center;
                        font-weight: 600; margin: 0 auto;">
                {num}
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"**{title}**  - {desc}")
        st.markdown("")

    st.markdown("### ⚠️ 注意事项")

    st.markdown("""
    <div style="padding: 16px; background: #FFF7E6; border-radius: 8px; border-left: 4px solid #FF7D00;">
        <div style="font-weight: 600; color: #FF7D00; margin-bottom: 8px;">⚠️ 重要提示</div>
        <ul style="color: var(--text-body); margin: 0; padding-left: 20px; line-height: 1.8;">
            <li>本工具仅供参考，核查结果不作为官方认证依据</li>
            <li>建议结合多方权威信源进行综合判断</li>
            <li>网络信息瞬息万变，请关注信息的时效性</li>
            <li>涉及重大事件请咨询相关部门或权威机构</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 🎯 风险等级说明")

    col1, col2, col3, col4 = st.columns(4)

    risk_info = [
        ("🟢", "低风险", "#E6FFF2", "#00B42A", "内容真实可靠"),
        ("🟡", "中风险", "#FFF7E6", "#FF7D00", "部分内容存疑"),
        ("🟠", "高风险", "#FFF1E6", "#F53F3F", "存在虚假信息"),
        ("🔴", "极高风险", "#FFE6E6", "#F53F3F", "恶意造谣传谣"),
    ]

    for emoji, level, bg, color, desc in risk_info:
        with eval(f"col{risk_info.index((emoji, level, bg, color, desc)) + 1}"):
            st.markdown(f"""
            <div style="padding: 16px; background: {bg}; border-radius: 8px; text-align: center;">
                <div style="font-size: 1.5rem; margin-bottom: 4px;">{emoji}</div>
                <div style="font-weight: 600; color: {color};">{level}</div>
                <div style="font-size: 0.8rem; color: var(--text-hint);">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def main():
    st.markdown(get_custom_css(), unsafe_allow_html=True)
    init_session_state()
    render_navbar()

    st.markdown('<div class="main-container">', unsafe_allow_html=True)

    current_page = st.session_state.current_page

    if current_page == '首页':
        render_home_page()
    elif current_page == '事实核查':
        render_fact_check_page()
    elif current_page == '历史记录':
        render_history_page()
    elif current_page == '系统设置':
        render_settings_page()
    elif current_page == '使用指南':
        render_guide_page()

    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="text-align: center; color: var(--text-hint); font-size: 0.8rem;
                padding: 24px 0; border-top: 1px solid var(--border); margin-top: 24px;">
        基于 Python + LangChain + Streamlit 构建 | 网络谣言辨识与事实核查智能助手
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()