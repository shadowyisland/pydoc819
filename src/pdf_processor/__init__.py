# src/pdf_processor/__init__.py

"""
PDF处理器模块 (pdf_processor)

此模块提供将PDF文件转换为一系列PNG图片的功能。
它封装了底层PDF处理库(PyMuPDF)的复杂性，为上层应用提供一个简单易用的接口。

主要功能:
- 将指定的PDF文件按页转换为PNG格式的图片。
- 支持处理单个PDF文件或指定目录下的所有PDF文件。
- 提供异常处理机制以应对文件不存在或PDF格式错误等问题。

可用的类:
- PdfConverter: 负责执行PDF到图片转换的核心类。
"""

# 将核心类PdfConverter提升到包的命名空间，方便外部调用
# 使用者可以直接通过 from src.pdf_processor import PdfConverter 来导入
from .converter import PdfConverter

__all__ = ["PdfConverter"]