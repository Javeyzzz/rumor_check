# 网络谣言辨识与事实核查智能助手

基于Python、LangChain、Streamlit构建的企业级谣言核查系统，提供智能风险分级、关键信息抽取、事实交叉验证、内容属性分类、标准化报告生成等完整功能。

***

## 📋 项目特性

| 功能模块         | 描述                                                |
| ------------ | ------------------------------------------------- |
| 🎯 **风险分级**  | 企业四级风险分级（低/中/高/极高风险）                              |
| 📊 **信息抽取**  | 智能抽取核心声明、主体、时间、地点、来源                              |
| 🔍 **事实核查**  | 本地知识库匹配 + 多源交叉验证                                  |
| 📝 **内容分类**  | 事实陈述/主观观点/情绪化表达/煽动性表达                             |
| 📄 **报告生成**  | 企业级标准化报告，支持Markdown/Word下载                        |
| 🎨 **专业界面**  | 淡蓝白主题，悬浮卡片式布局                                     |
| 🔌 **API配置** | 支持OpenAI/通义千问/智谱AI/讯飞星火/豆包/DeepSeek/Gemini/Claude |
| 🚀 **本地运行**  | 无需API即可完整演示                                       |
| 📁 **多格式输入** | 支持文本、Word、PDF、图片OCR                               |

***

## 🛠️ 技术栈

| 分类     | 技术          | 版本要求      |
| ------ | ----------- | --------- |
| Web框架  | Streamlit   | >= 1.35.0 |
| LLM集成  | LangChain   | >= 0.1.0  |
| HTTP请求 | requests    | >= 2.31.0 |
| Word处理 | python-docx | >= 1.1.0  |
| PDF处理  | PyPDF2      | >= 3.0.0  |
| 图片处理   | Pillow      | >= 10.0.0 |
| OCR识别  | pytesseract | >= 0.3.10 |
| 开发语言   | Python      | >= 3.11   |
| IDE推荐  | PyCharm     | 2025.3.3  |

***

## 📂 项目结构

```
rumor_check/
├── app.py                      # Streamlit主应用入口
├── config.py                   # 全局配置常量
├── llm_config.py              # LLM配置管理（支持多厂商API）
├── modules/
│   ├── __init__.py             # 模块导出声明
│   ├── risk_classifier.py     # 谣言风险分级模块
│   ├── information_extractor.py # 关键信息抽取模块
│   ├── fact_checker.py       # 多源事实核查模块
│   ├── content_classifier.py  # 内容属性分类模块
│   ├── report_generator.py    # 企业级报告生成模块
│   └── file_processor.py      # 文件处理模块（Word/PDF/图片/OCR）
├── knowledge_base/           # 辟谣知识库
│   └── rumor_knowledge.json  # 谣言核查知识库数据
├── 测试语句集.md             # 测试文本库
├── requirements.txt           # 完整依赖列表
└── README.md                 # 项目说明文档
```

***

## 🚀 快速开始

### 1️⃣ 环境准备

**必备软件：**

- Python 3.11 或更高版本 [下载](https://www.python.org/downloads/)
- PyCharm 2025.3.3（推荐）或其他IDE
- Git（可选，用于版本控制）

### 2️⃣ 创建虚拟环境

**Windows系统：**

```bash
# 进入项目目录
cd e:\PycharmWorkplace\experiment\rumor_check

# 创建虚拟环境（推荐使用.venv目录）
python -m venv .venv

# 激活虚拟环境
.venv\Scripts\activate
```

**macOS/Linux系统：**

```bash
# 进入项目目录
cd /path/to/rumor_check

# 创建虚拟环境
python3 -m venv .venv

# 激活虚拟环境
source .venv/bin/activate
```

### 3️⃣ 安装依赖

**方式一：使用国内镜像（推荐）**

```bash
# 安装基础依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=100
```

**方式二：官方源安装**

```bash
pip install -r requirements.txt
```

**方式三：手动安装（如需特定版本）**

```bash
pip install streamlit langchain requests python-docx PyPDF2 Pillow pytesseract
```

### 4️⃣ 配置API（可选）

**不配置API也可完整运行**，系统默认使用本地规则引擎。如需使用大模型API：

1. 在项目根目录创建 `.env` 文件：

```env
# ========== OpenAI ==========
OPENAI_API_KEY=your_openai_api_key_here

# ========== 阿里云通义千问 ==========
DASHSCOPE_API_KEY=your_dashscope_api_key_here

# ========== 百度豆包 ==========
DOUBAN_API_KEY=your_doubao_api_key_here

# ========== DeepSeek ==========
DEEPSEEK_API_KEY=your_deepseek_api_key_here

# ========== Google Gemini ==========
GEMINI_API_KEY=your_gemini_api_key_here

# ========== Anthropic Claude ==========
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# ========== 智谱AI ==========
ZHIPUAI_API_KEY=your_zhipu_api_key_here

# ========== 讯飞星火 ==========
XFYUN_APP_ID=your_xunfei_app_id
XFYUN_API_KEY=your_xunfei_api_key
XFYUN_API_SECRET=your_xunfei_api_secret
```

1. 在应用的「系统设置」页面选择API提供商并输入密钥

### 5️⃣ 启动应用

**方式一：PyCharm中运行（推荐）**

1. 打开PyCharm，导入项目
2. 确保已激活虚拟环境（右下角显示 `.venv`）
3. 右键点击 `app.py` → 选择 "Run 'app'"
4. 浏览器自动打开 <http://localhost:8501>

**方式二：命令行运行**

```bash
# 确保已激活虚拟环境
streamlit run app.py --server.port 8501
```

**方式三：指定端口运行**

```bash
# 端口被占用时使用其他端口
streamlit run app.py --server.port 8502
```

**方式四：局域网访问**

```bash
# 允许局域网内其他设备访问
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

### 6️⃣ 访问地址

| 访问方式  | 地址                        |
| ----- | ------------------------- |
| 本地访问  | <http://localhost:8501>   |
| 局域网访问 | <http://192.168.x.x:8501> |

***

## 📖 使用说明

### 首页

- 项目功能介绍
- 快速开始指南
- 特性展示

### 事实核查（核心页面）

1. **输入内容**：选择「直接输入文本」或「上传文件」
2. **开始核查**：点击「🔍 开始核查」按钮
3. **查看结果**：
   - 核查结果概览（风险等级、可信度、结论、分析模式）
   - 风险原因分析（分点展示）
   - 处理建议（分点展示）
   - 关键信息抽取（核心声明、主体、时间、地点、来源）
   - 事实核查详情（可折叠）
   - 内容属性分析（可折叠）
4. **下载报告**：支持Markdown和Word格式

### 历史记录

- 查看过往核查记录
- 支持单条删除和批量清空

### 系统设置

- API提供商选择
- 模型配置
- 温度参数调整
- 连接测试

### 使用指南

- 详细功能说明
- 风险等级标准
- 常见问题解答

***

## 🎯 风险等级标准

| 等级   | 图标 | 可信度范围  | 描述                   |
| ---- | -- | ------ | -------------------- |
| 低风险  | 🟢 | 70-95% | 内容客观真实、来源清晰、无夸张煽动    |
| 中风险  | 🟡 | 30-65% | 内容部分属实、来源模糊、存在轻微夸张   |
| 高风险  | 🟠 | 15-40% | 内容存在虚假偏差、来源不明、带有煽动焦虑 |
| 极高风险 | 🔴 | 5-20%  | 内容完全虚假、恶意造谣、带对立煽动    |

***

## 📊 内容属性分类

| 类型    | 描述          | 示例             |
| ----- | ----------- | -------------- |
| 事实陈述  | 客观可验证、无情绪   | "北京是中国的首都"     |
| 主观观点  | 个人评价、无法真伪验证 | "这部电影很好看"      |
| 情绪化表达 | 宣泄情绪、无恶意煽动  | "今天心情真差！"      |
| 煽动性表达 | 引导对立、煽动恐慌   | "大家快转发，不然就晚了！" |

***

## 🔧 常见问题

### Q1: 安装依赖失败

**解决方案：**

```bash
# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=100
```

### Q2: Streamlit命令找不到

**解决方案：**

```bash
# 确保激活虚拟环境
.venv\Scripts\activate

# 检查安装
python -c "import streamlit; print(streamlit.__version__)"
```

### Q3: 端口被占用

**解决方案：**

```bash
streamlit run app.py --server.port 8502
```

### Q4: API配置无效

**解决方案：**

- 检查API密钥是否正确
- 确认网络连接正常
- 查看API提供商文档
- 暂时使用规则引擎模式

### Q5: 文件上传失败

**解决方案：**

- 检查文件大小（限制20MB）
- 确认文件格式支持（docx/pdf/png/jpg/txt）
- 安装必要依赖（python-docx, PyPDF2, Pillow）

***

## 📦 部署说明

### 本地开发

```bash
streamlit run app.py --server.port 8501
```

### 云端部署（Streamlit Cloud）

1. 推送代码到GitHub
2. 访问 [Streamlit Cloud](https://streamlit.io/cloud)
3. 连接仓库并部署

### Docker部署（可选）

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "app.py", "--server.port", "8501"]
```

***

## 📝 开发指南

### 代码规范

- 遵循PEP 8规范
- 使用类型注解
- 添加函数文档字符串
- 模块化设计

### 添加新功能

1. 在 `modules/` 目录创建新模块
2. 在 `__init__.py` 中导出
3. 在 `app.py` 中集成
4. 更新UI展示

### 扩展知识库

编辑 `knowledge_base/rumor_knowledge.json` 添加新的辟谣数据

***

**项目亮点：**

- 完整的模块化架构
- 企业级UI界面设计
- 完善的异常处理机制
- 详细的文档说明
- 多种运行模式支持
- 无需付费API即可演示

***

## 📝 更新日志

### V1.2（当前版本）

- ✨ 新增多种大模型API支持（豆包、DeepSeek、Gemini、Claude）
- ✨ 优化可信度评分算法（与风险等级匹配）
- ✨ 报告文件名添加时间戳
- ✨ 悬浮卡片式布局优化
- ✨ 修复清空按钮错误
- ✨ 修复docx报告下载问题

### V1.1

- ✨ 新增多格式文件输入支持
- ✨ Word文档（.docx）读取
- ✨ PDF文档（.pdf）读取
- ✨ 图片OCR文字识别（.png/.jpg/.jpeg）
- ✨ 文本文件（.txt）读取

### V1.0

- ✨ 完整的谣言核查功能
- ✨ 企业级界面设计
- ✨ 四级风险分级
- ✨ 本地规则引擎
- ✨ API灵活配置
- ✨ 标准化报告生成

***

## 📄 许可证

本项目仅供学习交流使用，禁止用于商业用途。

***

## 📧 联系方式

如有问题或建议，欢迎提出Issue。

***

**最后更新时间：** 2026年5月7日\
**版本：** V1.2
