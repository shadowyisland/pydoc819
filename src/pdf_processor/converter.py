# 模块①: 实现将PDF分页并转换为PNG图片的功能
import fitz  # PyMuPDF库的别名
import os
from pathlib import Path
from typing import List, Union


class PdfConverter:
    """
    负责将PDF文件转换为PNG图片的类。

    该类封装了使用PyMuPDF库(fitz)进行PDF页面渲染和图片保存的逻辑，
    提供了将单个PDF文件或整个目录中的PDF文件转换为图片序列的功能。

    Attributes:
        input_dir (Path): 存放待处理PDF文件的目录路径。
        output_dir (Path): 存放转换后生成的PNG图片的目录路径。
    """

    def __init__(self, input_dir: Union[str, Path], output_dir: Union[str, Path]):
        """
        初始化PdfConverter实例。

        Args:
            input_dir (Union[str, Path]): 包含PDF文件的输入目录的路径。
            output_dir (Union[str, Path]): 用于保存输出PNG图片的目录的路径。
                                           如果目录不存在，将会被自动创建。
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)

        # 确保输出目录存在
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def convert_pdf_to_images(self, pdf_path: Union[str, Path]) -> List[str]:
        """
        将单个PDF文件的每一页转换为一张PNG图片。

        图片将以 {pdf_basename}_page_{page_number}.png 的格式命名，
        并保存在实例化的output_dir中。

        Args:
            pdf_path (Union[str, Path]): 待转换的PDF文件的完整路径。

        Returns:
            List[str]: 成功生成的图片文件的路径列表。

        Raises:
            FileNotFoundError: 如果指定的pdf_path不存在。
            Exception: 如果PDF文件已损坏或无法打开，会捕获并抛出fitz库的异常。
        """
        pdf_path = Path(pdf_path)
        if not pdf_path.is_file():
            raise FileNotFoundError(f"错误：未找到指定的PDF文件 -> {pdf_path}")

        image_paths = []
        try:
            # 打开PDF文件
            doc = fitz.open(pdf_path)

            # 提取PDF文件名（不含扩展名）用于命名输出图片
            pdf_basename = pdf_path.stem

            # 遍历PDF的每一页
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)  # 加载页面

                # 将页面渲染为像素图 (pixmap)。默认DPI为96，可以调整matrix来提高分辨率
                # 例如：mat = fitz.Matrix(2, 2) # 2倍缩放，DPI变为192
                pix = page.get_pixmap()

                # 定义输出图片的文件名和路径
                output_image_name = f"{pdf_basename}_page_{page_num + 1}.png"
                output_image_path = self.output_dir / output_image_name

                # 保存图片
                pix.save(output_image_path)
                image_paths.append(str(output_image_path))
                print(f"成功将 '{pdf_path.name}' 的第 {page_num + 1} 页转换为图片: '{output_image_path}'")

            doc.close()  # 关闭文档，释放资源

        except Exception as e:
            print(f"处理PDF文件 '{pdf_path.name}' 时发生错误: {e}")
            # 根据项目的需求，这里可以选择继续处理下一个文件或直接向上抛出异常
            raise

        return image_paths

    def process_all_pdfs_in_directory(self) -> dict[str, List[str]]:
        """
        处理在input_dir中找到的所有PDF文件，并将它们转换为图片。

        此方法会遍历输入目录下的所有文件，对每个以 '.pdf' 结尾的文件
        调用 convert_pdf_to_images 方法。

        Returns:
            dict[str, List[str]]: 一个字典，键是处理过的PDF文件路径，
                                  值是该PDF生成的所有图片路径的列表。
        """
        if not self.input_dir.is_dir():
            print(f"错误：输入目录不存在 -> {self.input_dir}")
            return {}

        processed_files = {}
        pdf_files = list(self.input_dir.glob("*.pdf"))

        if not pdf_files:
            print(f"警告：在目录 '{self.input_dir}' 中未找到任何PDF文件。")
            return {}

        print(f"在 '{self.input_dir}' 中找到 {len(pdf_files)} 个PDF文件，开始处理...")

        for pdf_path in pdf_files:
            try:
                image_paths = self.convert_pdf_to_images(pdf_path)
                processed_files[str(pdf_path)] = image_paths
            except Exception as e:
                # 记录单个文件处理失败的信息，但继续处理下一个文件
                print(f"处理文件 '{pdf_path.name}' 失败，跳过。错误详情: {e}")
                continue

        print("所有PDF文件处理完成。")
        return processed_files