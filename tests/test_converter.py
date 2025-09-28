# pydoc819/tests/test_converter.py

import os
import sys

# --- 将项目根目录添加到Python的模块搜索路径中 (这部分保持不变) ---
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
# ---------------------------------------------------------

from src.pdf_processor import PdfConverter


# --- Pytest 风格的改造 ---

# 1. 函数名以 "test_" 开头
def test_pdf_conversion_process():
    """
    测试完整的PDF转换流程。
    这个测试会检查：
    - 输入目录是否存在。
    - PdfConverter 是否能成功处理文件。
    - 是否有图片文件被实际生成。
    """
    print("--- 运行 Pytest 测试：test_pdf_conversion_process ---")

    # 定义输入和输出目录
    input_directory = os.path.join(project_root, 'data', 'input_pdfs')
    output_directory = os.path.join(project_root, 'data', 'output_images')

    # 断言 (Assert): 这是测试的核心。我们在这里验证条件是否为真。
    # 验证前提条件：确保输入目录存在且不为空
    assert os.path.exists(input_directory), f"测试失败：输入目录 '{input_directory}' 不存在！"
    assert len(os.listdir(input_directory)) > 0, f"测试失败：输入目录 '{input_directory}' 为空，请放入PDF文件！"

    # 初始化 PdfConverter
    converter = PdfConverter(input_dir=input_directory, output_dir=output_directory)

    # 执行转换
    processed_results = converter.process_all_pdfs_in_directory()

    # 验证处理结果
    assert processed_results, "测试失败：PdfConverter未能处理任何文件，返回了空结果。"
    assert len(processed_results) > 0, "测试失败：处理结果字典为空。"

    print(f"模块成功处理了 {len(processed_results)} 个PDF文件。")

    # 验证文件是否真实生成
    # 随机抽取一个处理结果进行验证
    first_pdf_path = list(processed_results.keys())[0]
    generated_images = processed_results[first_pdf_path]

    assert generated_images, f"测试失败：PDF '{first_pdf_path}' 没有生成任何图片。"

    first_image_path = generated_images[0]
    assert os.path.exists(first_image_path), f"测试失败：声称已生成的图片文件 '{first_image_path}' 实际不存在！"

    print(f"成功验证图片 '{os.path.basename(first_image_path)}' 已生成。")
    print("--- Pytest 测试通过 ---")

# 2. 不再需要 if __name__ == "__main__": 块
#    pytest 会自动发现并执行上面的 test_ 开头的函数。