# 项目主入口文件
# 负责编排和调用所有模块，执行完整流程

def main():
    print("开始处理PDF...")
    # 1. 读取PDF并转换为图片 (调用 pdf_processor)
    # 2. 对图片进行OCR识别 (调用 ocr_handler)
    # 3. 格式化识别结果 (调用 text_formatter)
    # 4. 将结果存入数据库 (调用 database)
    # 5. 从数据库提取文本，调用大模型处理 (调用 llm_processor)
    # 6. 处理并输出最终结果
    print("处理完成！")

if __name__ == "__main__":
    main()
