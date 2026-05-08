import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
KNOWLEDGE_DIR = DATA_DIR / "knowledge_base"
VECTOR_DB_DIR = DATA_DIR / "vector_db"
MODELS_DIR = BASE_DIR / "models"

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(KNOWLEDGE_DIR, exist_ok=True)
os.makedirs(VECTOR_DB_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

RUMOR_RISK_LEVELS = ["低风险", "中风险", "高风险", "极高风险"]

CONTENT_CATEGORIES = ["事实陈述", "主观观点", "情绪化表达", "煽动性表达"]

CHECK_RESULT_TYPES = ["真实", "部分真实", "虚假", "无法核实"]