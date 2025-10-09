import os
import concurrent.futures
from pathlib import Path

# 从项目中的各个模块导入所需的类
from src.database.db_manager import DatabaseManager
from src.ocr_handler.baidu_ocr import BaiduOcrClient
from src.pdf_processor.converter import PdfConverter
from src.text_formatter.custom_format import TextFormatter
from src.utils.config_loader import config


class DocumentProcessor:
    """
    协调所有模块以完成从文件到数据库的完整OCR处理流程。
    """

    def __init__(self):
        """初始化所有必要的服务组件。"""
        self.pdf_converter = PdfConverter()
        self.ocr_client = BaiduOcrClient()
        self.formatter = TextFormatter()
        self.db_manager = DatabaseManager()
        self.temp_dir = Path(config.get('paths', 'temp_dir'))

    def process_file(self, file_path: str) -> (bool, str):
        # 修改返回类型
        """
        ...
        :return: A tuple (success: bool, message: str)
        """
        """
        处理单个文件（PDF、PNG、JPG）的完整流程。
        包括：文件转换 -> OCR -> 格式化 -> 存储 -> 清理。
        """
        file = Path(file_path)
        if not file.exists():
            print(f"错误：文件不存在 -> {file_path}")
            return

        file_name = file.name
        file_type = file.suffix.replace('.', '').lower()

        print(f"\n===== 开始处理文件: {file_name} =====")
        all_page_results = []
        temp_image_paths = []

        try:
            # 步骤 1: 根据文件类型获取图片列表
            if file_type == 'pdf':
                temp_image_paths = self.pdf_converter.convert_pdf_to_images(file, self.temp_dir)
                image_paths_to_ocr = temp_image_paths
            elif file_type in ['png', 'jpg', 'jpeg']:
                image_paths_to_ocr = [str(file)]
            else:
                print(f"错误：不支持的文件类型 -> {file_type}")
                return

            # 步骤 2: 对图片列表进行OCR识别（并发处理）
            print(f"开始对 {len(image_paths_to_ocr)} 张图片进行OCR识别...")
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future_to_path = {executor.submit(self.ocr_client.recognize_text, path): path for path in
                                  image_paths_to_ocr}
                for i, future in enumerate(concurrent.futures.as_completed(future_to_path)):
                    path = future_to_path[future]
                    try:
                        result = future.result()
                        if result and 'words_result' in result:
                            # 为多页结果添加页码信息
                            page_num = i + 1
                            if file_type == 'pdf':  # 从文件名提取更精确的页码
                                page_num_str = Path(path).stem.split('_page_')[-1]
                                if page_num_str.isdigit():
                                    page_num = int(page_num_str)
                            result['page_num'] = page_num
                            all_page_results.append(result)
                            print(f"  > 识别成功: {Path(path).name}")
                    except Exception as exc:
                        print(f"  > 识别页面 {Path(path).name} 时出错: {exc}")

            if not all_page_results:
                print("错误：未能从文件中识别出任何文本。")
                return False, "未能从文件中识别出任何文本。"

            # 步骤 3: 格式化所有OCR结果
            print("正在格式化所有识别出的文本...")
            formatted_text = self.formatter.format_multiple_pages(all_page_results)

            # 步骤 4: 将结果存入数据库
            self.db_manager.add_document(file_name, file_type, formatted_text)

            print("===== 文件处理成功 =====")
            return True, f"文件 '{Path(file_path).name}' 处理成功并已存入数据库。"

        except Exception as e: # 添加一个 except 块来捕获所有异常
            error_message = f"处理文件 '{Path(file_path).name}' 时发生错误: {e}"
            print(error_message)
            return False, error_message

        finally:
            # 步骤 5: 清理临时文件
            if temp_image_paths:
                print("正在清理临时图片文件...")
                for path in temp_image_paths:
                    try:
                        os.remove(path)
                    except OSError as e:
                        print(f"删除临时文件 {path} 失败: {e}")
                print("清理完成。")
            self.db_manager.close_connection()