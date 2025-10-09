# 通用工具: 用于加载配置文件和环境变量的工具
import configparser
from pathlib import Path

# 定位到项目根目录下的 config.ini 文件
# Path(__file__) -> 当前文件路径
# .parent -> utils/
# .parent -> src/
# .parent -> pydoc819/
CONFIG_PATH = Path(__file__).parent.parent.parent / 'config.ini'


def load_config(path=CONFIG_PATH) -> configparser.ConfigParser:
    """
    加载并返回配置文件解析器对象。
    """
    if not path.exists():
        raise FileNotFoundError(f"配置文件未找到: {path}")

    config = configparser.ConfigParser()
    config.read(path, encoding='utf-8')
    return config


# 创建一个全局配置对象，供项目其他模块导入和使用
config = load_config()