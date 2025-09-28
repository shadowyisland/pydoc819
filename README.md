# pydoc819

这是一个用于处理PDF文件的自动化项目。

## 功能

1.  **PDF转换**: 读取PDF文件，将其每一页转换为PNG图片。
2.  **OCR识别**: 调用百度OCR服务识别图片中的文字。
3.  **文本格式化**: 对OCR结果进行自定义格式化。
4.  **数据存储**: 将格式化后的文本存入数据库。
5.  **大模型处理**: 从数据库中提取文本，使用阿里的Qwen大模型进行进一步处理。

## 如何运行

1.  **克隆或下载项目**

2.  **安装依赖**
    ```bash
    pip install -r requirements.txt
    ```

3.  **配置**
    - 复制 `config.py` 或创建 `.env` 文件。
    - 填入你的百度API密钥、阿里API密钥以及数据库连接信息。

4.  **放入PDF文件**
    - 将需要处理的PDF文件放入 `data/input_pdfs/` 文件夹中。

5.  **运行主程序**
    ```bash
    python main.py
    ```

## 项目结构
pydoc819/
├── data/
├── prompts/
├── src/
├── config.py
├── main.py
├── requirements.txt
└── README.md
