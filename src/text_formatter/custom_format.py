# 模块③: 定义并实现自定义的文本格式化函数
# encoding:utf-8
from dataclasses import dataclass
from typing import List, Dict, Any
import io


@dataclass
class TextBlock:
    """
    用于存储单个文字块及其位置信息的数据类。
    等同于Java中的TextBlock DTO。
    """
    text: str
    top: float
    left: float
    width: float
    height: float


class TextFormatter:
    """
    根据OCR识别结果（含位置信息），将文本格式化以重现原始文档布局。
    """

    def format_multiple_pages(self, page_results: List[Dict[str, Any]]) -> str:
        """
        处理一个文档的多页OCR结果，将它们格式化并合并成一个字符串。

        :param page_results: 一个列表，其中每个元素都是一页的OCR JSON结果（作为Python字典）。
                           每页的字典应包含一个唯一的页码标识，例如 'page_num'。
        :return: 包含所有页面、格式化后的完整文档字符串。
        """
        if not page_results:
            return "OCR结果为空或无法解析。"

        # 按页码排序，以防列表顺序错乱
        page_results.sort(key=lambda p: p.get('page_num', 0))

        final_output = io.StringIO()
        for page_data in page_results:
            page_num = page_data.get('page_num', '未知')

            # 格式化单页文本
            formatted_page_text = self.format_single_page(page_data)

            final_output.write(formatted_page_text)
            final_output.write("\n\n")
            final_output.write(f"================== 第 {page_num} 页 ==================\n")

        return final_output.getvalue()

    def format_single_page(self, ocr_result: Dict[str, Any]) -> str:
        """
        格式化单页的OCR结果。

        :param ocr_result: 单页的OCR JSON结果（作为Python字典）。
        :return: 格式化后的单页文本字符串。
        """
        blocks = self._create_text_blocks_from_json(ocr_result)
        return self._format_text_blocks(blocks)

    def _create_text_blocks_from_json(self, ocr_result: Dict[str, Any]) -> List[TextBlock]:
        """
        从百度OCR的JSON结果中解析出TextBlock列表。
        """
        blocks = []
        words_result = ocr_result.get("words_result", [])

        for item in words_result:
            words = item.get("words", "")
            location = item.get("location", {})
            blocks.append(TextBlock(
                text=words,
                top=float(location.get("top", 0)),
                left=float(location.get("left", 0)),
                width=float(location.get("width", 0)),
                height=float(location.get("height", 0)),
            ))
        return blocks

    def _format_text_blocks(self, blocks: List[TextBlock], line_tolerance: float = 0.5, min_space: int = 1) -> str:
        """
        将TextBlock列表格式化为具有原始布局的字符串。
        这是从Java代码直接翻译过来的核心算法。

        :param blocks: TextBlock对象列表。
        :param line_tolerance: 判断是否为同一行的容忍度（基于平均行高）。
        :param min_space: 两个文字块之间的最小空格数。
        :return: 格式化后的字符串。
        """
        if not blocks:
            return ""

        # 1. 计算平均行高、平均字符宽度和页面最小左边界
        total_height = sum(b.height for b in blocks)
        total_chars = sum(len(b.text) for b in blocks if b.text)
        total_char_width = sum(b.width for b in blocks if b.text)
        min_left = min(b.left for b in blocks) if blocks else 0

        avg_height = total_height / len(blocks) if blocks else 15.0
        avg_char_width = total_char_width / total_chars if total_chars > 0 else 10.0
        line_threshold = avg_height * line_tolerance

        # 2. 按垂直位置（top）和水平位置（left）对所有文字块进行排序
        blocks.sort(key=lambda b: (b.top, b.left))

        # 3. 将文字块分组到不同的行中
        lines: List[List[TextBlock]] = []
        if blocks:
            current_line = [blocks[0]]
            lines.append(current_line)
            # 使用第一个块的中心线作为当前行的基准
            current_line_mid = blocks[0].top + blocks[0].height / 2

            for block in blocks[1:]:
                block_mid = block.top + block.height / 2
                # 如果块的中心线在当前行基准的阈值范围内，则视为同一行
                if abs(block_mid - current_line_mid) <= line_threshold:
                    current_line.append(block)
                else:
                    # 否则，开启一个新行
                    current_line = [block]
                    lines.append(current_line)
                    current_line_mid = block_mid

        # 4. 构建最终输出字符串
        output_lines = []
        for line in lines:
            line.sort(key=lambda b: b.left)  # 确保行内也是从左到右排序

            line_builder = io.StringIO()
            prev_right = None

            # 处理行首缩进
            if line:
                first_block = line[0]
                indent = first_block.left - min_left
                if indent > avg_char_width:
                    indent_spaces = round(indent / avg_char_width)
                    line_builder.write(" " * indent_spaces)

            # 拼接行内所有文字块
            for block in line:
                if prev_right is None:
                    line_builder.write(block.text)
                else:
                    # 计算块间距并转换为空格
                    space_gap = block.left - prev_right
                    space_count = round(space_gap / avg_char_width)
                    space_count = max(min_space, space_count)
                    line_builder.write(" " * space_count)
                    line_builder.write(block.text)

                prev_right = block.left + block.width

            output_lines.append(line_builder.getvalue())

        return "\n".join(output_lines)


# --- 模块独立测试 ---
if __name__ == '__main__':
    # 假设这是从百度OCR API获取到的一页JSON结果
    sample_ocr_result_page1 = {
        "log_id": 1390584857033179136,
        "words_result_num": 3,
        "words_result": [
            {
                "words": "通用文字识别",
                "location": {"top": 20, "left": 55, "width": 120, "height": 30}
            },
            {
                "words": "（高精度版）",
                "location": {"top": 22, "left": 180, "width": 90, "height": 28}
            },
            {
                "words": "这是第二行，带缩进。",
                "location": {"top": 85, "left": 80, "width": 206, "height": 30}
            }
        ],
        "page_num": 1  # 我们手动添加一个页码字段
    }

    sample_ocr_result_page2 = {
        "log_id": 1390584857033179137,
        "words_result_num": 1,
        "words_result": [
            {
                "words": "这是第二页的内容。",
                "location": {"top": 50, "left": 50, "width": 180, "height": 30}
            }
        ],
        "page_num": 2
    }

    # 1. 创建TextFormatter实例
    formatter = TextFormatter()

    # 2. 测试格式化单页
    print("--- 测试单页格式化 ---")
    formatted_text_single = formatter.format_single_page(sample_ocr_result_page1)
    print(formatted_text_single)
    print("-" * 20)

    # 3. 测试格式化多页
    print("\n--- 测试多页格式化 ---")
    all_pages_results = [sample_ocr_result_page2, sample_ocr_result_page1]  # 故意打乱顺序
    formatted_text_multi = formatter.format_multiple_pages(all_pages_results)
    print(formatted_text_multi)
    print("-" * 20)