# 模块②: 封装调用百度OCR API的逻辑

# encoding:utf-8
import base64
import requests

from config import BAIDU_API_KEY, BAIDU_SECRET_KEY
# 导入我们创建的全局配置对象
from src.utils.config_loader import config

# 从配置中读取URL
OCR_URL = "https://aip.baidubce.com/rest/2.0/ocr/v1/accurate"
TOKEN_URL = "https://aip.baidubce.com/oauth/2.0/token"


class BaiduOcrClient:
    """
    封装了与百度OCR API交互的客户端。
    负责获取access_token并调用通用文字识别（高精度含位置版）接口。
    """

    def __init__(self):
        """
        初始化客户端，自动从配置文件加载凭据。
        """
        self.api_key = config.get('baidu_ocr', 'api_key')
        self.secret_key = config.get('baidu_ocr', 'secret_key')

        if '【' in self.api_key or '【' in self.secret_key:
            raise ValueError("请在 config.ini 文件中填写您的百度云 API Key 和 Secret Key。")

        self.access_token = self._get_access_token()
        if not self.access_token:
            raise Exception("获取百度OCR access_token 失败。请检查 API Key 和 Secret Key。")

        self.request_url = f"{OCR_URL}?access_token={self.access_token}"
        print("BaiduOcrClient 初始化成功，已获取 access_token。")

    def _get_access_token(self) -> str or None:
        """
        使用 API Key 和 Secret Key 获取 access_token。

        :return: 获取到的 access_token 字符串，失败则返回 None。
        """
        params = {
            "grant_type": "client_credentials",
            "client_id": self.api_key,
            "client_secret": self.secret_key,
        }
        try:
            response = requests.post(TOKEN_URL, params=params)
            response.raise_for_status()  # 如果请求失败（非2xx状态码），则抛出异常
            return response.json().get("access_token")
        except requests.RequestException as e:
            print(f"错误：获取 access_token 时发生网络错误: {e}")
            return None
        except Exception as e:
            print(f"错误：解析 access_token 响应时发生错误: {e}")
            return None

    def recognize_text(self, image_path: str) -> dict:
        """
        识别本地图片文件中的文字。

        :param image_path: 本地图片文件的路径。
        :return: 百度OCR API返回的JSON数据字典。
        """
        try:
            with open(image_path, 'rb') as f:
                img_bytes = f.read()
            return self.recognize_text_from_bytes(img_bytes)
        except FileNotFoundError:
            print(f"错误：文件未找到 -> {image_path}")
            return {}
        except Exception as e:
            print(f"错误：读取文件时发生错误 -> {e}")
            return {}

    def recognize_text_from_bytes(self, image_bytes: bytes) -> dict:
        """
        直接识别二进制图片数据中的文字。
        这是更通用的方法，例如处理PDF转换后的内存中的图片。

        :param image_bytes: 图片的二进制数据。
        :return: 百度OCR API返回的JSON数据字典。
        """
        # 将图片进行Base64编码
        img_base64 = base64.b64encode(image_bytes)

        params = {"image": img_base64}
        headers = {'content-type': 'application/x-www-form-urlencoded'}

        try:
            response = requests.post(self.request_url, data=params, headers=headers)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"错误：调用百度OCR API时发生网络错误: {e}")
            # 可以考虑在这里增加token刷新逻辑
            return {}


# --- 模块独立测试 ---
if __name__ == '__main__':
    # 使用这个部分来测试当前模块的功能是否正常

    # 1. 实例化客户端
    # 请确保上面的 BAIDU_API_KEY 和 BAIDU_SECRET_KEY 已被正确填写
    try:
        client = BaiduOcrClient(api_key=BAIDU_API_KEY, secret_key=BAIDU_SECRET_KEY)

        # 2. 指定一个本地图片文件进行测试
        # 请将 'path/to/your/test_image.png' 替换为你的图片路径
        test_image_file = 'path/to/your/test_image.png'

        print(f"\n--- 正在识别图片文件: {test_image_file} ---")
        result = client.recognize_text(test_image_file)

        # 3. 打印结果
        if result:
            import json
            print("识别成功！结果如下：")
            print(json.dumps(result, indent=4, ensure_ascii=False))
        else:
            print("识别失败。")

    except Exception as e:
        print(f"客户端初始化或测试过程中发生错误: {e}")