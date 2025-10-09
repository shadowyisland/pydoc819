# 模块⑤: 封装调用阿里Qwen大模型API的逻辑
# src/llm_processor/qwen_caller.py

import dashscope
from http import HTTPStatus
from typing import List

# 类型占位符，表示这是从 src.database.db_manager 模块导入的类
# 这样可以避免循环导入，同时为类型提示提供支持
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from src.database.db_manager import DbManager

class QwenCaller:
    """
    封装了调用阿里通义千问(Qwen)大模型API的逻辑。

    该类负责从数据库获取文本，结合Prompt模板，调用LLM API，
    并返回模型的处理结果。

    Attributes:
        db_manager (DbManager): 一个数据库管理器实例，用于查询数据。
        api_key (str): 调用Qwen模型所需的API密钥。
        model_name (str): 要使用的Qwen模型名称 (例如: 'qwen-turbo')。
    """

    def __init__(self, db_manager: 'DbManager', api_key: str, model_name: str = 'qwen-turbo'):
        """
        初始化QwenCaller实例。

        Args:
            db_manager (DbManager): 一个配置好的数据库管理器实例。
            api_key (str): 用于访问阿里Qwen API的密钥。
            model_name (str, optional): 指定要调用的模型名称。
                                        默认为 'qwen-turbo'。
        """
        self.db_manager = db_manager
        self.api_key = api_key
        self.model_name = model_name
        dashscope.api_key = self.api_key

    def _get_combined_ocr_text(self, file_name: str) -> str:
        """
        从数据库中检索并合并指定文件的所有OCR文本。

        此方法通过DbManager查询与特定文件名关联的所有文本片段，
        并将它们合并成一个单一的字符串，每个片段之间用换行符分隔。

        Args:
            file_name (str): 要查询的原始PDF文件名 (不含扩展名)。

        Returns:
            str: 合并后的完整OCR文本。

        Raises:
            ValueError: 如果在数据库中找不到与该文件名相关的任何文本。
        """
        print(f"正在从数据库中为文件 '{file_name}' 提取OCR文本...")
        # 假设db_manager有一个名为 get_ocr_texts_by_filename 的方法
        # 该方法返回一个包含ocrContext列内容的字符串列表
        ocr_texts: List[str] = self.db_manager.get_ocr_texts_by_filename(file_name)

        if not ocr_texts:
            raise ValueError(f"数据库中未找到与文件名 '{file_name}' 相关的OCR文本。")

        print(f"成功提取 {len(ocr_texts)} 页文本，正在合并...")
        # 使用两个换行符来分隔不同页面的内容，以在上下文中提供清晰的界限
        return "\n\n---\n\n".join(ocr_texts)

    def _load_prompt_template(self, prompt_path: str) -> str:
        """
        从指定路径加载Prompt模板文件。

        Args:
            prompt_path (str): Prompt模板文件的路径。

        Returns:
            str: 从文件中读取的Prompt模板内容。

        Raises:
            FileNotFoundError: 如果指定的Prompt文件路径不存在。
        """
        try:
            with open(prompt_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            print(f"错误: Prompt模板文件未找到，路径: {prompt_path}")
            raise

    def get_llm_response(self, file_name: str, prompt_path: str) -> str:
        """
        获取并处理单个文件的LLM响应。

        这是该类的主要公共方法。它编排了整个流程：获取文本 -> 加载Prompt
        -> 格式化输入 -> 调用API -> 返回结果。

        Args:
            file_name (str): 目标文件的名称 (不含扩展名)。
            prompt_path (str): Prompt模板文件的路径。

        Returns:
            str: 从Qwen大模型返回的经过处理的文本结果。

        Raises:
            Exception: 如果API调用失败或返回非成功状态码。
        """
        try:
            # 1. 从数据库获取并合并OCR文本
            combined_text = self._get_combined_ocr_text(file_name)

            # 2. 加载Prompt模板
            prompt_template = self._load_prompt_template(prompt_path)

            # 3. 将OCR文本填充到Prompt模板中
            final_prompt = prompt_template.format(ocr_text=combined_text)

            print(f"正在为文件 '{file_name}' 调用Qwen大模型...")
            # 4. 调用Qwen API
            response = dashscope.Generation.call(
                model=self.model_name,
                messages=[{'role': 'user', 'content': final_prompt}],
                result_format='text'  # 明确指定我们想要纯文本结果
            )

            # 5. 检查和处理响应
            if response.status_code == HTTPStatus.OK:
                print(f"成功获取来自Qwen模型的响应。")
                llm_output = response.output.text
                return llm_output.strip()
            else:
                # API返回了错误
                error_message = (
                    f"调用Qwen API失败。状态码: {response.status_code}, "
                    f"错误代码: {response.code}, "
                    f"错误信息: {response.message}"
                )
                print(error_message)
                raise Exception(error_message)

        except (ValueError, FileNotFoundError) as e:
            # 捕获已知的数据或文件问题，并重新抛出
            raise e
        except Exception as e:
            # 捕获所有其他异常，例如网络问题或dashscope库内部错误
            print(f"调用LLM时发生未知错误: {e}")
            raise Exception(f"处理文件 '{file_name}' 时发生意外的LLM错误。")