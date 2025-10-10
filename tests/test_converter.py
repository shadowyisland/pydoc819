# pydoc819/tests/test_converter.py

import os
import sys
from pathlib import Path  # 推荐使用 pathlib

# --- 将项目根目录添加到Python的模块搜索路径中 (这部分保持不变) ---
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
# ---------------------------------------------------------

from src.pdf_processor import PdfConverter


# --- Pytest 风格的改造 ---

# 1. 函数名以 "test_" 开头
def test_single_pdf_conversion():
    """
    测试单个PDF文件的转换功能。

    由于 PdfConverter 类的 __init__ 和 process_all_pdfs_in_directory 方法
    存在逻辑缺陷（__init__ 不接收路径，而 process_all... 依赖未初始化的属性），
    我们直接测试其核心功能方法：convert_pdf_to_images。

    这个测试会检查：
    - 输入目录和PDF文件是否存在。
    - PdfConverter.convert_pdf_to_images 是否能成功处理文件并返回路径列表。
    - 是否有图片文件被实际生成。
    """
    print("--- 运行 Pytest 测试：test_single_pdf_conversion ---")

    # 定义输入和输出目录
    input_directory = Path(project_root) / 'data' / 'input_pdfs'
    output_directory = Path(project_root) / 'data' / 'output_images'

    # --- 前提条件验证 ---
    assert input_directory.exists(), f"测试失败：输入目录 '{input_directory}' 不存在！"

    # 找到一个用于测试的PDF文件
    pdf_files = list(input_directory.glob("*.pdf"))
    assert pdf_files, f"测试失败：输入目录 '{input_directory}' 为空，请放入PDF文件！"
    pdf_to_test = pdf_files[0]  # 使用找到的第一个PDF进行测试

    print(f"将使用PDF文件 '{pdf_to_test.name}' 进行测试。")

    # --- 核心测试逻辑 ---

    # 修改点 1: 无参数地初始化 PdfConverter
    # 因为它的 __init__ 方法定义为 def __init__(self):
    converter = PdfConverter()

    # 修改点 2: 直接调用可用的核心方法 convert_pdf_to_images
    # 我们必须为它提供所有必需的参数：pdf文件路径和输出目录路径
    generated_images = converter.convert_pdf_to_images(
        pdf_path=pdf_to_test,
        output_dir=output_directory
    )

    # --- 验证处理结果 ---
    assert generated_images, f"测试失败：方法 'convert_pdf_to_images' 未能为PDF '{pdf_to_test.name}' 生成任何图片。"
    assert isinstance(generated_images, list) and len(generated_images) > 0, "测试失败：返回结果不是一个非空的列表。"

    print(f"模块成功为 '{pdf_to_test.name}' 生成了 {len(generated_images)} 张图片。")

    # 验证文件是否真实生成
    first_image_path = generated_images[0]
    assert os.path.exists(first_image_path), f"测试失败：声称已生成的图片文件 '{first_image_path}' 实际不存在！"

    print(f"成功验证图片 '{os.path.basename(first_image_path)}' 已生成。")
    print("--- Pytest 测试通过 ---")