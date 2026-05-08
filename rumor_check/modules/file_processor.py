"""
文件处理模块 - 支持多格式文件输入
包含：docx文档、PDF文档、PNG/JPG图片（OCR识别）
"""

import io
from typing import Optional, Tuple, Dict, Any
from pathlib import Path
import logging

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False
    logger.warning("python-docx not installed, docx support disabled")

try:
    import PyPDF2
    HAS_PDF = True
except ImportError:
    HAS_PDF = False
    logger.warning("PyPDF2 not installed, pdf support disabled")

try:
    from PIL import Image
    import pytesseract
    HAS_OCR = True
except ImportError:
    HAS_OCR = False
    logger.warning("Pillow or pytesseract not installed, OCR support disabled")


class FileProcessor:
    """
    文件处理器 - 支持多种格式文件输入
    """
    
    def __init__(self):
        self.supported_formats = {
            'docx': self._process_docx,
            'pdf': self._process_pdf,
            'png': self._process_image,
            'jpg': self._process_image,
            'jpeg': self._process_image,
            'txt': self._process_txt
        }
    
    def process_file(self, uploaded_file) -> Tuple[bool, str, str]:
        """
        处理上传的文件
        
        Args:
            uploaded_file: Streamlit上传的文件对象
            
        Returns:
            (success: bool, content: str, message: str)
        """
        if uploaded_file is None:
            return False, "", "未选择文件"
        
        # 获取文件扩展名
        file_name = uploaded_file.name
        ext = Path(file_name).suffix.lower().lstrip('.')
        
        # 检查格式支持
        if ext not in self.supported_formats:
            return False, "", f"不支持的文件格式: .{ext}"
        
        # 调用对应的处理函数
        try:
            return self.supported_formats[ext](uploaded_file)
        except Exception as e:
            logger.error(f"处理文件失败: {str(e)}", exc_info=True)
            return False, "", f"文件处理失败: {str(e)}"
    
    def _process_docx(self, uploaded_file) -> Tuple[bool, str, str]:
        """处理docx文档"""
        if not HAS_DOCX:
            return False, "", "请安装 python-docx: pip install python-docx"
        
        try:
            doc = Document(uploaded_file)
            content = []
            
            # 提取段落
            for para in doc.paragraphs:
                if para.text.strip():
                    content.append(para.text)
            
            # 提取表格
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text)
                    if row_text:
                        content.append(" | ".join(row_text))
            
            text_content = "\n".join(content)
            
            if not text_content.strip():
                return False, "", "文档内容为空"
            
            return True, text_content, f"成功读取docx文档，共 {len(content)} 段"
        
        except Exception as e:
            return False, "", f"读取docx文档失败: {str(e)}"
    
    def _process_pdf(self, uploaded_file) -> Tuple[bool, str, str]:
        """处理PDF文档"""
        if not HAS_PDF:
            return False, "", "请安装 PyPDF2: pip install PyPDF2"
        
        try:
            pdf_reader = PyPDF2.PdfReader(uploaded_file)
            content = []
            
            # 逐页读取
            num_pages = len(pdf_reader.pages)
            for page_num in range(num_pages):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                if text.strip():
                    content.append(f"--- 第{page_num+1}页 ---")
                    content.append(text)
            
            text_content = "\n".join(content)
            
            if not text_content.strip():
                return False, "", "PDF文档内容为空"
            
            return True, text_content, f"成功读取PDF文档，共 {num_pages} 页"
        
        except Exception as e:
            return False, "", f"读取PDF文档失败: {str(e)}"
    
    def _process_image(self, uploaded_file) -> Tuple[bool, str, str]:
        """处理图片（OCR识别）"""
        if not HAS_OCR:
            return False, "", "请安装 Pillow 和 pytesseract: pip install Pillow pytesseract"
        
        try:
            image = Image.open(uploaded_file)
            
            # OCR识别文字
            text = pytesseract.image_to_string(image, lang='chi_sim+eng')
            
            if not text.strip():
                return False, "", "图片中未识别到文字"
            
            return True, text, f"成功从图片中识别文字，共 {len(text)} 个字符"
        
        except Exception as e:
            return False, "", f"OCR识别失败: {str(e)}"
    
    def _process_txt(self, uploaded_file) -> Tuple[bool, str, str]:
        """处理txt文本文件"""
        try:
            stringio = io.StringIO(uploaded_file.getvalue().decode('utf-8'))
            content = stringio.read()
            
            if not content.strip():
                return False, "", "文本文件内容为空"
            
            return True, content, f"成功读取文本文件，共 {len(content)} 个字符"
        
        except Exception as e:
            return False, "", f"读取文本文件失败: {str(e)}"
    
    def get_supported_formats(self) -> list:
        """获取支持的文件格式列表"""
        return ['docx', 'pdf', 'png', 'jpg', 'jpeg', 'txt']
    
    def get_file_size_limit(self) -> int:
        """获取文件大小限制（MB）"""
        return 20  # 20MB
