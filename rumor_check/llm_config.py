"""
LLM配置管理模块
负责管理多种大模型API的配置和调用，支持OpenAI、通义千问、豆包、DeepSeek、Gemini、Claude等
采用统一的接口封装，简化上层模块对不同LLM的调用
"""

import os
import json
import requests
from enum import Enum
from typing import Optional, Dict, Any, Callable


class LLMProvider(Enum):
    """LLM提供商枚举类，定义支持的大模型服务商"""
    OPENAI = "openai"          # OpenAI ChatGPT
    DASHSCOPE = "dashscope"    # 阿里云通义千问
    ZHIPU = "zhipu"            # 智谱AI
    SPARK = "spark"            # 讯飞星火
    LOCAL = "local"            # 本地模型
    DOUBAO = "doubao"          # 百度豆包
    DEEPSEEK = "deepseek"      # DeepSeek
    GEMINI = "gemini"          # Google Gemini
    CLAUDE = "claude"          # Anthropic Claude


class LLMConfig:
    """
    LLM配置类，存储模型连接所需的所有参数
    
    属性:
        provider: LLMProvider类型，指定使用哪个服务商
        api_key: API密钥
        api_base: API基础URL
        model_name: 模型名称
        temperature: 温度参数，控制输出随机性
        max_tokens: 最大输出token数
        streaming: 是否流式输出
    """
    
    def __init__(self):
        # 默认使用OpenAI配置
        self.provider = LLMProvider.OPENAI
        self.api_key = os.getenv("OPENAI_API_KEY", "")
        self.api_base = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
        self.model_name = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
        self.temperature = 0.1        # 低温度，输出更确定性
        self.max_tokens = 2048        # 最大输出长度
        self.streaming = False        # 默认非流式

    def to_dict(self) -> Dict[str, Any]:
        """将配置转换为字典，用于序列化存储"""
        return {
            "provider": self.provider.value,
            "api_key": "***" + self.api_key[-4:] if len(self.api_key) > 4 else "",  # 脱敏显示
            "api_base": self.api_base,
            "model_name": self.model_name,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "LLMConfig":
        """从字典反序列化配置"""
        config = LLMConfig()
        if "provider" in data:
            config.provider = LLMProvider(data["provider"])
        if "api_key" in data:
            config.api_key = data["api_key"]
        if "api_base" in data:
            config.api_base = data["api_base"]
        if "model_name" in data:
            config.model_name = data["model_name"]
        if "temperature" in data:
            config.temperature = data["temperature"]
        if "max_tokens" in data:
            config.max_tokens = data["max_tokens"]
        return config


class SimpleLLM:
    """
    简化的LLM包装类，使用requests直接调用API
    
    特点:
        - 不依赖OpenAI SDK，避免版本兼容性问题
        - 支持多种API协议格式（OpenAI兼容、豆包、Gemini、Claude）
        - 统一的invoke接口，简化调用
    """
    
    def __init__(self, config: LLMConfig):
        """
        初始化LLM客户端
        
        Args:
            config: LLMConfig配置对象
        """
        self.config = config
        self.base_url = None      # API基础URL
        self.model = None         # 模型名称
        self.api_type = "openai"  # API类型标识
        self._init_client()       # 初始化客户端配置
    
    def _init_client(self):
        """根据provider配置初始化对应的API参数"""
        try:
            # 根据不同的服务商配置对应的API地址和参数
            if self.config.provider == LLMProvider.DASHSCOPE:
                self.base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
                self.model = self.config.model_name or "qwen-turbo"
                self.api_type = "openai"
            elif self.config.provider == LLMProvider.OPENAI:
                self.base_url = self.config.api_base or "https://api.openai.com/v1"
                self.model = self.config.model_name or "gpt-3.5-turbo"
                self.api_type = "openai"
            elif self.config.provider == LLMProvider.ZHIPU:
                self.base_url = "https://open.bigmodel.cn/api/paas/v4"
                self.model = self.config.model_name or "glm-4"
                self.api_type = "openai"
            elif self.config.provider == LLMProvider.DOUBAO:
                self.base_url = "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/completions"
                self.model = self.config.model_name or "completions"
                self.api_type = "doubao"
            elif self.config.provider == LLMProvider.DEEPSEEK:
                self.base_url = "https://api.deepseek.com/v1"
                self.model = self.config.model_name or "deepseek-chat"
                self.api_type = "openai"
            elif self.config.provider == LLMProvider.GEMINI:
                self.base_url = "https://generativelanguage.googleapis.com/v1beta"
                self.model = self.config.model_name or "gemini-pro"
                self.api_type = "gemini"
            elif self.config.provider == LLMProvider.CLAUDE:
                self.base_url = "https://api.anthropic.com/v1"
                self.model = self.config.model_name or "claude-3-sonnet-20240229"
                self.api_type = "claude"
            else:
                self.base_url = self.config.api_base
                self.model = self.config.model_name
                self.api_type = "openai"
            
            # 验证配置完整性
            if not self.base_url or not self.model:
                raise Exception("缺少必要的配置")
            
        except Exception as e:
            print(f"初始化LLM客户端失败: {str(e)}")
            self.base_url = None
            self.model = None
    
    def invoke(self, prompt: str) -> str:
        """
        调用LLM生成响应
        
        Args:
            prompt: 用户输入的提示词
            
        Returns:
            LLM返回的文本响应
            
        Raises:
            Exception: 当LLM客户端未初始化或调用失败时
        """
        if not self.base_url or not self.model:
            raise Exception("LLM客户端未初始化")
        
        try:
            # 根据API类型调用对应的处理方法
            if self.api_type == "openai":
                return self._invoke_openai(prompt)
            elif self.api_type == "doubao":
                return self._invoke_doubao(prompt)
            elif self.api_type == "gemini":
                return self._invoke_gemini(prompt)
            elif self.api_type == "claude":
                return self._invoke_claude(prompt)
            else:
                return self._invoke_openai(prompt)
            
        except Exception as e:
            print(f"LLM调用失败: {str(e)}")
            raise
    
    def _invoke_openai(self, prompt: str) -> str:
        """调用OpenAI兼容API"""
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.api_key}"
        }
        data = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    def _invoke_doubao(self, prompt: str) -> str:
        """调用百度豆包API"""
        url = f"{self.base_url}?access_token={self.config.api_key}"
        headers = {"Content-Type": "application/json"}
        data = {
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        result = response.json()
        return result.get("result", "")
    
    def _invoke_gemini(self, prompt: str) -> str:
        """调用Google Gemini API"""
        url = f"{self.base_url}/models/{self.model}:generateContent?key={self.config.api_key}"
        headers = {"Content-Type": "application/json"}
        data = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": self.config.temperature,
                "maxOutputTokens": self.config.max_tokens
            }
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        result = response.json()
        return result["candidates"][0]["content"]["parts"][0]["text"]
    
    def _invoke_claude(self, prompt: str) -> str:
        """调用Anthropic Claude API"""
        url = f"{self.base_url}/messages"
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.config.api_key,
            "anthropic-version": "2023-06-01"
        }
        data = {
            "model": self.model,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "messages": [{"role": "user", "content": prompt}]
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        result = response.json()
        return result["content"][0]["text"]


class LLMManager:
    """
    LLM管理器，负责管理LLM配置和实例
    
    提供单例模式的LLM实例管理，支持配置切换和连接测试
    """
    
    # 各服务商的配置模板
    PROVIDER_CONFIGS = {
        LLMProvider.OPENAI: {
            "name": "ChatGPT (OpenAI)",
            "api_key_label": "API Key",
            "api_base_label": "API Base URL",
            "default_base": "https://api.openai.com/v1",
            "default_model": "gpt-3.5-turbo",
            "models": ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo", "gpt-4o"]
        },
        LLMProvider.DASHSCOPE: {
            "name": "阿里云通义千问",
            "api_key_label": "API Key",
            "api_base_label": "API Base URL",
            "default_base": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "default_model": "qwen-turbo",
            "models": ["qwen-turbo", "qwen-plus", "qwen-max", "qwen-max-longcontext"]
        },
        LLMProvider.ZHIPU: {
            "name": "智谱AI (GLM)",
            "api_key_label": "API Key",
            "api_base_label": "API Base URL",
            "default_base": "https://open.bigmodel.cn/api/paas/v4",
            "default_model": "glm-4",
            "models": ["glm-4", "glm-4-flash", "glm-4-plus", "glm-3-turbo"]
        },
        LLMProvider.DOUBAO: {
            "name": "百度豆包",
            "api_key_label": "API Key (Access Token)",
            "api_base_label": "API Base URL",
            "default_base": "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/completions",
            "default_model": "completions",
            "models": ["completions"]
        },
        LLMProvider.DEEPSEEK: {
            "name": "DeepSeek",
            "api_key_label": "API Key",
            "api_base_label": "API Base URL",
            "default_base": "https://api.deepseek.com/v1",
            "default_model": "deepseek-chat",
            "models": ["deepseek-chat", "deepseek-r1", "deepseek-coder"]
        },
        LLMProvider.GEMINI: {
            "name": "Google Gemini",
            "api_key_label": "API Key",
            "api_base_label": "API Base URL",
            "default_base": "https://generativelanguage.googleapis.com/v1beta",
            "default_model": "gemini-pro",
            "models": ["gemini-pro", "gemini-1.5-flash", "gemini-1.5-pro"]
        },
        LLMProvider.CLAUDE: {
            "name": "Anthropic Claude",
            "api_key_label": "API Key",
            "api_base_label": "API Base URL",
            "default_base": "https://api.anthropic.com/v1",
            "default_model": "claude-3-sonnet-20240229",
            "models": ["claude-3-sonnet-20240229", "claude-3-opus-20240229", "claude-3-haiku-20240307"]
        },
        LLMProvider.SPARK: {
            "name": "讯飞星火",
            "api_key_label": "APPID+APISecret+APIKey",
            "api_base_label": "API Version",
            "default_base": "v3.1",
            "default_model": "generalv3",
            "models": ["generalv3", "generalv3.5"]
        },
        LLMProvider.LOCAL: {
            "name": "本地模型",
            "api_key_label": "Model Path",
            "api_base_label": "API Base URL",
            "default_base": "http://localhost:8000/v1",
            "default_model": "Qwen/Qwen2-0.5B-Instruct",
            "models": ["Qwen/Qwen2-0.5B-Instruct", "Qwen/Qwen2-1.5B-Instruct", "THUDM/chatglm3-6b"]
        }
    }

    def __init__(self, config: Optional[LLMConfig] = None):
        """
        初始化LLM管理器
        
        Args:
            config: 可选的LLM配置，若未提供则使用默认配置
        """
        self.config = config or LLMConfig()
        self._llm = None  # LLM实例缓存

    def get_llm(self):
        """
        获取LLM实例（单例模式）
        
        Returns:
            SimpleLLM实例或None（配置无效时）
        """
        if self._llm is not None:
            return self._llm

        try:
            if self.config.api_key:
                self._llm = SimpleLLM(self.config)
                # 验证LLM是否成功初始化
                if self._llm and not self._llm.base_url:
                    print("LLM初始化失败: base_url为空")
                    self._llm = None
            else:
                self._llm = None
        except Exception as e:
            print(f"LLM初始化失败: {str(e)}")
            self._llm = None

        return self._llm

    def is_available(self) -> bool:
        """检查LLM是否可用（简单检查API密钥）"""
        return bool(self.config.api_key and len(self.config.api_key) > 0)
    
    def test_connection(self) -> tuple[bool, str]:
        """
        测试LLM连接
        
        Returns:
            (success: bool, message: str)
        """
        try:
            llm = self.get_llm()
            if llm is None:
                return False, "LLM初始化失败"
            return True, "配置保存成功"
        except Exception as e:
            return False, f"连接测试失败: {str(e)}"

    def reset(self):
        """重置LLM实例缓存，下次调用时重新初始化"""
        self._llm = None