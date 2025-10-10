# 通用工具: 用于加载配置文件和环境变量的工具
import configparser
from pathlib import Path

# 定位到项目根目录下的 config.ini 文件
# Path(__file__) -> 当前文件路径
# .parent -> utils/
# .parent -> src/
# .parent -> pydoc819/
PROJECT_ROOT = Path(__file__).parent.parent.parent
CONFIG_PATH = PROJECT_ROOT / 'config.ini'


def load_config(path=CONFIG_PATH) -> configparser.ConfigParser:
    """
    加载并返回配置文件解析器对象。
    """
    if not path.exists():
        raise FileNotFoundError(f"配置文件未找到: {path}")

    config = configparser.ConfigParser()
    config.read(path, encoding='utf-8')

    # 将 [paths] 部分的所有相对路径转换为绝对路径
    if 'paths' in config:
        for key, value in config['paths'].items():
            # os.path.isabs() 检查是否已经是绝对路径
            # 如果不是，就以项目根目录为基准进行拼接
            if not Path(value).is_absolute():
                absolute_path = PROJECT_ROOT / value
                config.set('paths', key, str(absolute_path))

    return config


# 创建一个全局配置对象，供项目其他模块导入和使用
config = load_config()