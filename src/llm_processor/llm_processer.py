# src/llm_processor/llm_processor.py

import sys
from pathlib import Path
import dashscope
from http import HTTPStatus

# 动态添加项目根目录到Python路径
if __name__ == '__main__' and str(Path(__file__).parent.parent.parent) not in sys.path:
    project_root_for_ide = Path(__file__).parent.parent.parent
    sys.path.insert(0, str(project_root_for_ide))

from src.database.db_manager import DatabaseManager
from src.utils.config_loader import config


class LlmClient:
    """
    一个与通义千问大型语言模型（LLM）服务交互的真实客户端。
    """

    def __init__(self):
        self.api_key = config.get('llm_service', 'api_key', fallback=None)
        if not self.api_key or self.api_key == 'YOUR_QWEN_API_KEY_HERE':
            raise ValueError("错误：LLM的API密钥未在 config.ini 文件中配置。")
        dashscope.api_key = self.api_key

    def generate_text(self, prompt: str) -> str:
        print("\n--- 正在向通义千问LLM发送请求 (部分内容) ---")
        print(prompt[:200] + "...")
        print("---------------------------------------")
        try:
            response = dashscope.Generation.call(model='qwen-turbo', prompt=prompt, result_format='text')
            if response.status_code == HTTPStatus.OK:
                print("LLM响应成功接收！")
                return response.output.text
            else:
                error_message = (
                    f"请求通义千问API失败！状态码: {response.status_code}, 错误代码: {response.code}, 错误信息: {response.message}")
                print(error_message)
                return ""
        except Exception as e:
            print(f"调用LLM API时发生未知异常: {e}")
            import traceback
            traceback.print_exc()
            return ""


class LlmProcessor:
    """
    协调从数据库检索文本、使用通义千问处理并写回结果的流程。
    """

    def __init__(self):
        self.db_manager = DatabaseManager()
        self.llm_client = LlmClient()
        self.prompt_template = self._load_prompt_template()

    def _load_prompt_template(self) -> str:
        try:
            project_root = Path(__file__).parent.parent.parent
            prompt_file_path = project_root / "prompts" / "qwen_prompt.txt"
            print(f"正在从 '{prompt_file_path}' 读取提示词模板...")
            with open(prompt_file_path, 'r', encoding='utf-8') as f:
                template = f.read()
            if '{document_content}' not in template:
                raise ValueError("提示词模板文件中缺少 '{document_content}' 占位符。")
            return template
        except FileNotFoundError:
            print(f"错误：提示词文件未找到！路径: {prompt_file_path}")
            raise

    def generate_llm_response_for_document(self, document_filename: str) -> (bool, str):
        print(f"\n===== 开始为文件: {document_filename} 生成LLM响应 =====")
        # 这里使用传入的 document_filename 参数来从数据库读取指定的记录
        document_content = self.db_manager.get_ocr_content(document_filename)

        if not document_content:
            message = f"错误：在数据库中未找到文件 '{document_filename}' 或其OCR内容为空。"
            print(message)
            self.db_manager.close_connection()
            return False, message

        prompt = self.prompt_template.format(document_content=document_content)
        llm_response = self.llm_client.generate_text(prompt)

        if not llm_response:
            message = "错误：LLM未能生成任何响应，或API调用失败。"
            print(message)
            self.db_manager.close_connection()
            return False, message

        print(f"正在将LLM响应写回数据库 'documents.qwenContent'...")
        self.db_manager.update_qwen_content(document_filename, llm_response)
        self.db_manager.close_connection()

        success_message = f"文件 '{document_filename}' 的LLM响应已成功生成并存入数据库。"
        print(success_message)
        print(f"===== 处理完成 =====")
        return True, llm_response


# ==============================================================================
#  ↓↓↓  用于独立测试本模块的入口  ↓↓↓
# ==============================================================================
if __name__ == '__main__':
    project_root = Path(__file__).parent.parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    print("=" * 60)
    print("🚀 正在以独立模式运行 llm_processor.py 进行内部测试...")
    print(f"已将项目根目录 '{project_root}' 临时添加到Python路径。")
    print("=" * 60)

    from src.database.db_manager import DatabaseManager

    # 定义一个用于本次独立测试的文件名。在实际应用中（例如在 main.py 中调用时），
    # 你会传入一个动态的、真实的文件名给 generate_llm_response_for_document 方法。
    TEST_FILENAME = '病案[2025129268][2025-07-14].pdf'
    TEST_OCR_CONTENT = '这是一段在 llm_processor.py 内部测试时自动插入的OCR文本。这段话的目的是验证模块是否能正确读取数据库，并调用LLM模型进行处理。'

    print("\n--- 准备测试环境 ---")
    print(f"将在数据库中插入/更新测试记录: '{TEST_FILENAME}'")
    db_for_setup = DatabaseManager()

    try:
        db_for_setup.cursor.execute("DELETE FROM documents WHERE fileName = ?", (TEST_FILENAME,))
        db_for_setup.cursor.execute(
            "INSERT INTO documents (fileName, type, ocrContent) VALUES (?, ?, ?)",
            (TEST_FILENAME, 'test', TEST_OCR_CONTENT)
        )
        db_for_setup.conn.commit()
        print("✅ 测试数据准备就绪。")
    except Exception as e:
        print(f"❌ 准备测试数据时出错: {e}")
    finally:
        db_for_setup.close_connection()

    print("\n--- 开始执行 LlmProcessor ---")
    try:
        processor = LlmProcessor()
        success, response = processor.generate_llm_response_for_document(TEST_FILENAME)

        print("\n--- 测试结果 ---")
        if success:
            print("✅ 模块独立测试成功！")
            print("\nLLM响应内容预览:")
            print("-" * 20)
            print(response)
            print("-" * 20)

            print("\n正在从数据库回读数据进行验证...")
            db_for_verify = DatabaseManager()
            retrieved_content = db_for_verify.get_qwen_content(TEST_FILENAME)
            db_for_verify.close_connection()
            if retrieved_content and retrieved_content == response:
                print("✅ 验证成功：数据库中的qwenContent与模型输出一致。")
            else:
                print("❌ 验证失败：数据库中的内容与模型输出不匹配。")
        else:
            print(f"❌ 模块独立测试失败: {response}")

    except Exception as e:
        print(f"\n❌ 测试过程中发生严重错误: {e}")
        import traceback

        traceback.print_exc()