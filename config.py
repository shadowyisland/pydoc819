# 项目配置文件
# 建议使用环境变量配合 .env 文件来管理敏感信息

# 百度OCR API配置
BAIDU_APP_ID = 'YOUR_BAIDU_APP_ID'
BAIDU_API_KEY = 'YOUR_BAIDU_API_KEY'
BAIDU_SECRET_KEY = 'YOUR_BAIDU_SECRET_KEY'

# 阿里Qwen大模型API配置
QWEN_API_KEY = 'YOUR_QWEN_API_KEY'
QWEN_MODEL_NAME = 'qwen-turbo' # 或其他你需要的模型

# 数据库配置
DB_TYPE = 'sqlite' # 例如: 'sqlite', 'mysql', 'postgresql'
DB_HOST = 'localhost'
DB_PORT = 3306
DB_USER = 'root'
DB_PASSWORD = 'password'
DB_NAME = 'my_database'

# 文件路径配置
INPUT_PDF_DIR = 'data/input_pdfs'
OUTPUT_IMAGE_DIR = 'data/output_images'
PROMPT_FILE_PATH = 'prompts/qwen_prompt.txt'
