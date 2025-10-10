# main.py

import sys
from pathlib import Path
import time

# --- 动态设置Python路径 ---
# 确保无论从哪里运行main.py，都能找到src目录下的模块
project_root = Path(__file__).parent
sys.path.append(str(project_root))
# -------------------------

from src.utils.config_loader import config
from src.processor.document_processor import DocumentProcessor
from src.llm_processor.llm_processer import LlmProcessor
from src.excel_handler.excel_maker import ExcelMaker


def process_single_file(pdf_path: Path) -> bool:
    """
    对单个PDF文件执行完整的处理流程（OCR -> LLM -> Excel）。

    :param pdf_path: PDF文件的完整路径对象。
    :return: 如果所有步骤都成功，返回 True，否则返回 False。
    """
    file_name = pdf_path.name
    print("-" * 60)
    print(f"▶️ 开始处理文件: {file_name}")
    print("-" * 60)

    try:
        # --- 步骤 1: OCR处理 ---
        # 假设 DocumentProcessor 封装了 PDF->Image->Text->Save to DB 的完整流程。
        # 这是最理想的设计，让 main.py 的逻辑保持清晰。
        print("  -- 步骤 1/3: 正在执行OCR和数据入库...")
        doc_processor = DocumentProcessor()
        ocr_success, ocr_message = doc_processor.process_file(str(pdf_path))
        if not ocr_success:
            print(f"  ❌ OCR处理失败: {ocr_message}")
            return False
        print("  ✅ OCR处理并入库成功！")

        # --- 步骤 2: LLM分析 ---
        print("  -- 步骤 2/3: 正在调用LLM进行智能分析...")
        llm_processor = LlmProcessor()
        llm_success, llm_response = llm_processor.generate_llm_response_for_document(file_name)
        if not llm_success:
            print(f"  ❌ LLM分析失败: {llm_response}")
            return False
        print("  ✅ LLM分析并更新数据库成功！")

        # --- 步骤 3: 生成Excel报告 ---
        print("  -- 步骤 3/3: 正在生成Excel报告...")
        excel_maker = ExcelMaker()
        excel_success, excel_path = excel_maker.create_excel_from_db(file_name)
        if not excel_success:
            print(f"  ❌ Excel报告生成失败: {excel_path}")
            return False
        print(f"  ✅ Excel报告生成成功！")

        print(f"\n🎉 文件 '{file_name}' 已成功处理完毕！")
        return True

    except Exception as e:
        print(f"  ❌ 处理文件 '{file_name}' 时发生未知严重错误: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """
    程序主入口，负责扫描输入目录并协调处理所有PDF文件。
    """
    print("========================================================")
    print("🚀 医疗报告自动化处理系统启动 🚀")
    print("========================================================")
    start_time = time.time()

    # 从配置文件读取PDF输入目录
    input_dir_str = config.get('paths', 'pdf_input_path', fallback='data/input_pdfs')
    input_dir = project_root / input_dir_str

    if not input_dir.exists():
        print(f"错误：输入目录 '{input_dir}' 不存在，请检查 config.ini 文件配置。")
        return

    # 扫描目录下的所有 .pdf 文件
    pdf_files = list(input_dir.glob("*.pdf"))

    if not pdf_files:
        print(f"在目录 '{input_dir}' 中未找到任何PDF文件。")
        return

    total_files = len(pdf_files)
    print(f"发现 {total_files} 个待处理的PDF文件。\n")

    success_count = 0
    failure_count = 0

    for i, pdf_path in enumerate(pdf_files, 1):
        print(f"--- (进度: {i}/{total_files}) ---")
        if process_single_file(pdf_path):
            success_count += 1
        else:
            failure_count += 1
        print("\n")

    end_time = time.time()
    total_time = end_time - start_time

    print("========================================================")
    print("🏁 所有文件处理完毕 🏁")
    print("--------------------------------------------------------")
    print(f"  成功处理: {success_count} 个文件")
    print(f"  处理失败: {failure_count} 个文件")
    print(f"  总耗时: {total_time:.2f} 秒")
    print("========================================================")


if __name__ == "__main__":
    # --- 一个重要的假设 ---
    # 我们假设您已经实现了 src/processor/document_processor.py 文件，
    # 并且它有一个名为 DocumentProcessor 的类，该类有一个 .process(filepath) 方法
    # 用于执行从PDF到OCR文本并存入数据库的全套操作。
    # 如果您的实现不同，请相应调整 步骤1 的代码。
    main()