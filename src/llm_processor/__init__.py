# src/llm_processor/__init__.py

"""
大语言模型处理器模块 (llm_processor)

此模块负责与大语言模型（LLM）进行交互，以从格式化的文本中提取和分析信息。

主要功能:
- 从数据库中获取指定文件的OCR文本。
- 加载并格式化预定义的Prompt模板。
- 调用阿里Qwen大模型的API，并传递格式化后的Prompt。
- 处理API的响应，并返回最终的分析结果。

可用的类:
- QwenCaller: 封装了与阿里Qwen模型API交互的核心逻辑。
"""

# 将核心类QwenCaller提升到包的命名空间，方便外部调用
# 使用者可以直接通过 from src.llm_processor import QwenCaller 来导入
from .qwen_caller import QwenCaller

__all__ = ["QwenCaller"]