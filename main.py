# 项目主入口文件
# 负责编排和调用所有模块，执行完整流程

import argparse
import sys
from pathlib import Path

# 将src目录添加到Python路径中，以便能够导入其中的模块
# 这是一个常见的做法，确保在任何地方运行main.py都能找到src
sys.path.append(str(Path(__file__).parent))

from src.processor.document_processor import DocumentProcessor

# def main():
#     print("开始处理PDF...")
#     # 1. 读取PDF并转换为图片 (调用 pdf_processor)
#     # 2. 对图片进行OCR识别 (调用 ocr_handler)
#     # 3. 格式化识别结果 (调用 text_formatter)
#     # 4. 将结果存入数据库 (调用 database)
#     # 5. 从数据库提取文本，调用大模型处理 (调用 llm_processor)
#     # 6. 处理并输出最终结果
#     print("处理完成！")
#
# if __name__ == "__main__":
#     main()

def main():
    """
    程序主入口，负责解析命令行参数并启动文档处理器。
    """
    parser = argparse.ArgumentParser(description="文档OCR处理工具：将PDF/图片文件识别、格式化并存入数据库。")
    parser.add_argument("file_path", type=str, help="要处理的单个文件的路径（PDF, PNG, JPG）。")

    args = parser.parse_args()

    try:
        # 实例化并运行处理器
        processor = DocumentProcessor()
        processor.process_file(args.file_path)
    except Exception as e:
        print(f"\n处理过程中发生严重错误: {e}")
        # 在实际应用中，这里应该有更详细的日志记录
        # import traceback
        # traceback.print_exc()


if __name__ == '__main__':
    main()
