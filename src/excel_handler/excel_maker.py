import json
import pandas as pd
from pathlib import Path
import sys
import re

if __name__ == '__main__' and str(Path(__file__).parent.parent.parent) not in sys.path:
    project_root_for_ide = Path(__file__).parent.parent.parent
    sys.path.insert(0, str(project_root_for_ide))

from src.database.db_manager import DatabaseManager
from src.utils.config_loader import config


class ExcelMaker:
    def __init__(self):
        self.db_manager = DatabaseManager()
        output_path_str = config.get('paths', 'excel_output_path', fallback='data/output_excel')
        project_root = Path(__file__).parent.parent.parent
        self.output_dir = project_root / output_path_str
        self.output_dir.mkdir(parents=True, exist_ok=True)
        # print(f"Excel文件将保存在: {self.output_dir}") # 在main.py中有打印，这里可以注释掉

    def create_excel_from_db(self, file_name: str) -> tuple[bool, str]:
        # print(f"\n===== 开始为文件 '{file_name}' 生成Excel报告 =====") # 在main.py中有打印，这里可以注释掉

        qwen_content = self.db_manager.get_qwen_content(file_name)
        self.db_manager.close_connection()

        if not qwen_content:
            message = f"错误：在数据库中未找到文件 '{file_name}' 或其 'qwenContent' 为空。"
            # print(message) # main.py会打印失败信息
            return False, message

        json_match = re.search(r'\{.*\}', qwen_content, re.DOTALL)
        if not json_match:
            message = f"错误：在 '{file_name}' 的 'qwenContent' 中未能找到有效的JSON结构。"
            return False, message

        pure_json_string = json_match.group(0)

        try:
            data = json.loads(pure_json_string)
        except json.JSONDecodeError:
            message = f"错误：'{file_name}' 的 'qwenContent' 不是有效的JSON。"
            return False, message

        # --- 【关键修复】 ---
        # 之前的检查是: if not isinstance(data, dict) or not data:
        # 这会导致空字典 {} 被判断为失败。
        # 我们修改为：只检查它是不是一个字典即可。
        # 即使是空字典，我们也让它继续，pandas可以处理空字典（生成一个0行的DataFrame）。
        if not isinstance(data, dict):
            message = f"错误：解析后的内容不是一个字典（dict）类型。内容: {type(data)}"
            return False, message

        # 增加一个对空字典的友好提示，但不报错
        if not data:
            message = f"警告：LLM未能从文本中提取出任何有效信息（返回空字典）。将不会生成Excel文件。"
            print(f"  {message}")
            return True, message  # 注意：我们返回 True，因为这不算是一个程序错误
        # --- 【修复结束】 ---

        # print("JSON内容解析成功！正在生成Excel...")

        df = pd.json_normalize(data)
        output_filename = f"{Path(file_name).stem}.xlsx"
        output_filepath = self.output_dir / output_filename

        try:
            df.to_excel(output_filepath, index=False, engine='openpyxl')
            success_message = f"文件已成功生成于: {output_filepath}"
            # print(f"✅ {success_message}")
            # print("===== 处理完成 =====")
            return True, success_message
        except Exception as e:
            error_message = f"保存Excel文件时发生错误: {e}"
            return False, error_message


# ==============================================================================
#  ↓↓↓  用于独立测试本模块的入口 (保持不变)  ↓↓↓
# ==============================================================================
if __name__ == '__main__':
    print("=" * 60)
    print("🚀 正在以独立模式运行 excel_maker.py，直接读取真实数据进行测试...")
    print("=" * 60)

    # 确保这里的文件名与你刚刚用 llm_processer 处理的文件名一致
    REAL_FILENAME_TO_TEST = '病案[2025129268][2025-07-14].pdf'

    print(f"\n测试目标文件: '{REAL_FILENAME_TO_TEST}'")
    print("\n--- 开始执行 ExcelMaker ---")

    try:
        excel_maker = ExcelMaker()
        success, result = excel_maker.create_excel_from_db(REAL_FILENAME_TO_TEST)

        if success:
            print(f"\n✅ 模块独立测试成功，Excel文件位于: {result}")
        else:
            print(f"\n❌ 模块独立测试失败: {result}")

    except Exception as e:
        print(f"\n❌ 测试过程中发生严重错误: {e}")
        import traceback

        traceback.print_exc()