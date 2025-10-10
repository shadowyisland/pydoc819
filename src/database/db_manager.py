# 模块④: 封装数据库的连接、增、删、改、查等操作
# encoding:utf-8
import sqlite3
import os
from datetime import datetime
from src.utils.config_loader import config


class DatabaseManager:
    """
    一个用于管理OCR结果数据库的类。
    负责创建数据库、表，以及添加和查询文档记录。
    """

    def __init__(self):
        """
        初始化数据库管理器，自动从配置文件加载数据库路径。
        """
        db_path = config.get('paths', 'database_path')
        self.db_path = db_path
        # 在连接数据库之前，确保数据库文件所在的目录存在
        db_directory = os.path.dirname(self.db_path)
        os.makedirs(db_directory, exist_ok=True)
        # 连接到SQLite数据库。如果文件不存在，会自动创建。
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        # 调用方法，如果表不存在，则创建它
        self._create_documents_table()
        # 【新增】检查并添加 qwenContent 列，以兼容旧的数据库结构
        self._add_qwen_content_column_if_not_exists()

    def _create_documents_table(self):
        """
        创建一个名为 'documents' 的表，如果它还不存在的话。
        """
        # 使用 """...""" 可以方便地编写多行SQL语句
        create_table_query = """
                             CREATE TABLE IF NOT EXISTS documents \
                             ( \
                                 id \
                                 INTEGER \
                                 PRIMARY \
                                 KEY \
                                 AUTOINCREMENT, \
                                 fileName \
                                 TEXT \
                                 NOT \
                                 NULL, \
                                 type \
                                 TEXT, \
                                 ocrContent \
                                 TEXT \
                                 NOT \
                                 NULL, \
                                 qwenContent \
                                 TEXT \
                                 NOT \
                                 NULL, \
                                 createdAt \
                                 DATETIME \
                                 DEFAULT \
                                 CURRENT_TIMESTAMP
                             ); \
                             """
        self.cursor.execute(create_table_query)
        self.conn.commit()
        print(f"表 'documents' 已成功加载或创建于数据库 '{self.db_path}' 中。")

    def _add_qwen_content_column_if_not_exists(self):
        """检查 'documents' 表是否包含 'qwenContent' 列，如果不包含则添加。"""
        try:
            self.cursor.execute("PRAGMA table_info(documents);")
            columns = [row[1] for row in self.cursor.fetchall()]
            if 'qwenContent' not in columns:
                print("检测到旧版数据表，正在添加 'qwenContent' 列...")
                self.cursor.execute("ALTER TABLE documents ADD COLUMN qwenContent TEXT;")
                self.conn.commit()
                print("'qwenContent' 列已成功添加。")
        except sqlite3.Error as e:
            print(f"检查或添加 'qwenContent' 列时出错: {e}")

    def add_document(self, file_name: str, file_type: str, ocr_content: str) -> int:
        """
        向数据库中添加一条新的文档记录。

        :param file_name: 上传的文件名。
        :param file_type: 文件的类型（扩展名）。
        :param ocr_content: OCR识别并格式化后的文本内容。
        :return: 新插入记录的ID。
        """
        insert_query = """
                       INSERT INTO documents (fileName, type, ocrContent)
                       VALUES (?, ?, ?); \
                       """
        # 使用 '?'作为占位符可以防止SQL注入攻击，这是一种安全的做法。
        self.cursor.execute(insert_query, (file_name, file_type, ocr_content))
        self.conn.commit()

        new_id = self.cursor.lastrowid
        print(f"成功添加文档 '{file_name}' 到数据库，记录ID为 {new_id}。")
        return new_id

    def get_document_by_filename(self, file_name: str) -> tuple or None:
        """
        根据文件名从数据库中检索一条文档记录。

        :param file_name: 要查询的文件名。
        :return: 包含记录数据的元组 (id, fileName, type, ocrContent, createdAt)，如果未找到则返回 None。
        """
        select_query = "SELECT * FROM documents WHERE fileName = ?;"
        self.cursor.execute(select_query, (file_name,))
        # fetchone() 获取查询结果的第一条记录
        return self.cursor.fetchone()

    def close_connection(self):
        """
        关闭数据库连接。
        """
        if self.conn:
            self.conn.close()
            print("数据库连接已关闭。")

    def get_ocr_content(self, file_name: str) -> str | None:
        """根据文件名从数据库中仅检索 OCR 内容。"""
        try:
            self.cursor.execute("SELECT ocrContent FROM documents WHERE fileName = ?", (file_name,))
            result = self.cursor.fetchone()
            return result[0] if result else None
        except sqlite3.Error as e:
            print(f"从数据库获取 OCR 内容失败 (文件名: {file_name}): {e}")
            return None

    def update_qwen_content(self, file_name: str, qwen_content: str):
        """根据文件名更新记录的 qwenContent 字段。"""
        try:
            self.cursor.execute("UPDATE documents SET qwenContent = ? WHERE fileName = ?", (qwen_content, file_name))
            self.conn.commit()
            print(f"成功更新文件 '{file_name}' 的 qwenContent。")
        except sqlite3.Error as e:
            print(f"向数据库更新 qwenContent 失败 (文件名: {file_name}): {e}")

    def get_qwen_content(self, file_name: str) -> str | None:
        """根据文件名从数据库中仅检索 Qwen (LLM) 的处理结果。"""
        try:
            self.cursor.execute("SELECT qwenContent FROM documents WHERE fileName = ?", (file_name,))
            result = self.cursor.fetchone()
            return result[0] if result else None
        except sqlite3.Error as e:
            print(f"从数据库获取 qwenContent 失败 (文件名: {file_name}): {e}")
            return None

# --- 使用示例 ---
if __name__ == '__main__':
    print("--- 数据库管理器测试 ---")

    # 1. 创建数据库管理器实例
    # 这将在脚本所在的目录下创建一个名为 'my_ocr_database.db' 的文件
    db_manager = DatabaseManager()

    # 2. 准备一些示例数据
    sample_file_name = "patient_record_001.pdf"
    # 从文件名中自动提取类型
    sample_file_type = os.path.splitext(sample_file_name)[1].replace('.', '')  # 结果为 'pdf'

    # 模拟经过格式化处理后的OCR内容
    sample_ocr_content = """
    通用文字识别   （高精度版）

        这是第二行，带缩进。
    ================== 第 1 页 ==================
    """

    # 3. 添加一条新记录到数据库
    db_manager.add_document(
        file_name=sample_file_name,
        file_type=sample_file_type,
        ocr_content=sample_ocr_content
    )

    # 4. 根据文件名查询刚刚添加的记录
    print(f"\n--- 正在查询文件 '{sample_file_name}' 的记录... ---")
    retrieved_record = db_manager.get_document_by_filename(sample_file_name)

    if retrieved_record:
        print("查询成功！记录内容如下：")
        # 记录是一个元组，我们可以按索引访问
        record_id, file_name, file_type, ocr_content, created_at = retrieved_record
        print(f"  ID: {record_id}")
        print(f"  文件名 (fileName): {file_name}")
        print(f"  文件类型 (type): {file_type}")
        print(f"  创建时间 (createdAt): {created_at}")
        print(f"  OCR内容 (ocrContent):\n{ocr_content}")
    else:
        print(f"未能找到文件 '{sample_file_name}' 的记录。")

    # 5. 关闭数据库连接
    db_manager.close_connection()