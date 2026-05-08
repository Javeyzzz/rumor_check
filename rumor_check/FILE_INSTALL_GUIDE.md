# 文件处理功能安装指南

## 📋 功能概述

新增的文件处理模块支持以下格式：

| 格式 | 说明 | 依赖库 |
|------|------|--------|
| **.docx** | Word文档 | python-docx |
| **.pdf** | PDF文档 | PyPDF2 |
| **.png/.jpg/.jpeg** | 图片（OCR识别） | Pillow + pytesseract |
| **.txt** | 文本文件 | 无需额外依赖 |

---

## 🚀 快速安装

### 方式一：完整安装（推荐）

```bash
# 在虚拟环境中执行
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 方式二：按需安装

如果您只需要部分功能，可以选择性安装：

```bash
# 核心依赖（必需）
pip install streamlit langchain langchain-community pydantic python-dotenv markdown

# Word文档支持
pip install python-docx

# PDF文档支持
pip install PyPDF2

# 图片OCR支持
pip install Pillow pytesseract
```

---

## ⚠️ OCR功能特殊说明

### Tesseract OCR引擎安装

**重要提示：** pytesseract只是Python包装，需要先安装Tesseract OCR引擎！

#### Windows

1. 下载Tesseract安装程序：
   - 官方下载：https://github.com/UB-Mannheim/tesseract/wiki
   - 推荐下载：tesseract-ocr-w64-setup-v5.3.3.exe

2. 安装时注意：
   - 安装路径建议：`C:\Program Files\Tesseract-OCR`
   - 记得勾选"中文简体语言包"（简体中文支持）

3. 配置环境变量（可选）：
   - 将 `C:\Program Files\Tesseract-OCR` 添加到PATH

4. 在代码中指定路径（如未配置环境变量）：
   ```python
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

#### macOS

```bash
# 使用Homebrew安装
brew install tesseract
brew install tesseract-lang  # 安装中文语言包
```

#### Linux (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
sudo apt-get install tesseract-ocr-chi-sim  # 简体中文支持
```

---

## 📝 使用说明

### 应用内使用

1. 启动应用后，进入「事实核查」页面
2. 选择「📁 上传文件」选项
3. 选择文件类型并上传
4. 点击「🔄 提取文件内容」
5. 提取成功后点击「🔍 开始核查」

### 支持的文件格式

- Word文档：`.docx`（旧版`.doc`不支持）
- PDF文档：`.pdf`（纯文本PDF，扫描版需要OCR）
- 图片：`.png`, `.jpg`, `.jpeg`
- 文本文件：`.txt`

### 文件大小限制

- 默认：20MB（可在代码中修改）

---

## 🔧 故障排除

### 问题1：提示"请安装 python-docx"

**解决方案：**
```bash
pip install python-docx
```

### 问题2：提示"请安装 PyPDF2"

**解决方案：**
```bash
pip install PyPDF2
```

### 问题3：提示"请安装 Pillow 和 pytesseract"

**解决方案：**
```bash
pip install Pillow pytesseract
# 并安装Tesseract OCR引擎（见上方说明）
```

### 问题4：OCR识别不到文字

**可能原因：**
- 图片清晰度不够
- 未安装中文语言包
- Tesseract未正确配置

**解决步骤：**
1. 检查图片质量
2. 确认安装了中文语言包
3. 指定Tesseract路径：
   ```python
   import pytesseract
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

### 问题5：PDF读取失败

**可能原因：**
- PDF是加密的
- PDF是纯图片扫描版（需要OCR）
- PDF版本过新

**解决方案：**
- 尝试将PDF转换为图片后使用OCR识别

---

## 📁 文件结构

```
modules/
└── file_processor.py    # 文件处理模块（新增）

app.py                   # 已更新，加入文件上传UI
requirements.txt         # 已更新，加入文件处理依赖
requirements_simple.txt  # 极简版依赖（无文件处理）
FILE_INSTALL_GUIDE.md    # 本安装指南
```

---

## 💡 技术说明

### 模块架构

```python
FileProcessor
├── .process_file()          # 主入口：根据文件扩展名分发
├── ._process_docx()         # 处理Word文档
├── ._process_pdf()          # 处理PDF文档
├── ._process_image()        # 处理图片（OCR）
└── ._process_txt()          # 处理文本文件
```

### 错误处理

模块具有完善的异常处理：
- 格式不支持检测
- 依赖库缺失检测
- 文件内容为空检测
- 友好的错误提示

---

## 🔄 降级方案

如果不想安装OCR，可以：

1. 使用 `requirements_simple.txt` 安装
2. 仅使用直接文本输入功能
3. 或仅安装部分文件格式支持

---

## 📞 常见问题

**Q: 不安装OCR可以用吗？**

A: 可以！您可以：
- 使用直接文本输入
- 上传Word、PDF、txt文件（不含图片内容）

**Q: 扫描版PDF可以识别吗？**

A: 需要OCR支持。建议：
- 将PDF转换为图片
- 使用图片上传功能进行OCR识别

**Q: 支持哪些语言？**

A: 中文简体 + 英文（默认）。安装其他语言包后可以支持更多语言。

---

## 📚 参考资源

- Tesseract官方文档：https://github.com/tesseract-ocr/tesseract
- python-docx文档：https://python-docx.readthedocs.io/
- PyPDF2文档：https://pypdf2.readthedocs.io/
- Pillow文档：https://pillow.readthedocs.io/

---

**最后更新：** 2026年5月1日
