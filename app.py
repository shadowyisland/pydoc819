import os
import sys
from pathlib import Path
from flask import Flask, request, jsonify, render_template

# 确保可以导入src目录下的模块
sys.path.append(str(Path(__file__).parent))
from src.processor.document_processor import DocumentProcessor

# vvvvvv  1. 导入全局配置对象  vvvvvv
from src.utils.config_loader import config
# --- Flask 应用配置 ---
app = Flask(__name__)
# vvvvvv  2. 从配置中读取上传文件夹路径  vvvvvv
# 定义上传文件的目标文件夹，现在从 config.ini 读取
# config.get('paths', 'upload_dir') 会返回一个字符串，如 'sources'
# Path(...) 将其转换为一个路径对象，确保跨平台兼容性
UPLOAD_FOLDER = Path(config.get('paths', 'upload_dir'))
# 确保上传文件夹存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = str(UPLOAD_FOLDER) # Flask配置需要字符串


# --- 路由定义 ---

@app.route('/')
def index():
    """渲染主页面"""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """处理文件上传请求"""
    if 'file' not in request.files:
        return jsonify({'status': 'error', 'message': '没有文件部分'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'status': 'error', 'message': '未选择文件'}), 400

    if file:
        filename = file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        print(f"文件已保存到: {file_path}")
        return jsonify({
            'status': 'success',
            'filename': filename
        })


@app.route('/recognize', methods=['POST'])
def recognize_file():
    """处理单个文件的识别请求"""
    data = request.get_json()
    if not data or 'filename' not in data:
        return jsonify({'status': 'error', 'message': '缺少文件名'}), 400

    filename = data['filename']
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    if not os.path.exists(file_path):
        return jsonify({'status': 'error', 'message': f'文件 {filename} 不存在'}), 404

    try:
        # 实例化并运行处理器
        processor = DocumentProcessor()
        success, message = processor.process_file(file_path)

        if success:
            return jsonify({'status': 'success', 'message': message})
        else:
            return jsonify({'status': 'error', 'message': message}), 500

    except Exception as e:
        # 捕获初始化或配置阶段的错误 (例如 config.ini 问题)
        print(f"调用DocumentProcessor时发生严重错误: {e}")
        return jsonify({'status': 'error', 'message': f'服务器内部错误: {e}'}), 500


@app.route('/delete', methods=['POST'])
def delete_file():
    """处理文件删除请求"""
    data = request.get_json()
    if not data or 'filename' not in data:
        return jsonify({'status': 'error', 'message': '缺少文件名'}), 400

    filename = data['filename']
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    if os.path.exists(file_path):
        os.remove(file_path)
        print(f"文件已删除: {file_path}")
        return jsonify({'status': 'success', 'message': '文件已删除'})
    else:
        return jsonify({'status': 'error', 'message': '文件不存在'}), 404


if __name__ == '__main__':
    print("OCR应用已启动，请在浏览器中打开 http://127.0.0.1:5000")
    app.run(debug=True)  # debug=True 方便开发调试