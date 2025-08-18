# -*- coding: utf-8 -*-
"""
CSV问答HTTP服务器
提供RESTful API接口调用csv_ag.py功能
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import csv_ag
import traceback

app = Flask(__name__)
CORS(app)  # 允许跨域访问

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    try:
        # 检查CSV文件和模块是否正常
        import os
        qr_exists = os.path.exists('QR台账.csv')
        supplier_exists = os.path.exists('供应商质量问题台账.csv')
        
        return jsonify({
            'status': 'healthy' if (qr_exists and supplier_exists) else 'unhealthy',
            'qr_file_exists': qr_exists,
            'supplier_file_exists': supplier_exists,
            'message': 'CSV问答服务运行正常' if (qr_exists and supplier_exists) else '缺少必要的CSV文件'
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'message': 'CSV问答服务健康检查失败'
        }), 500

@app.route('/ask', methods=['POST'])
def ask_question():
    """问答接口"""
    try:
        print(f"📥 收到POST请求")
        print(f"📄 Request Headers: {dict(request.headers)}")
        print(f"📄 Request Content-Type: {request.content_type}")
        
        data = request.get_json()
        print(f"📄 Request JSON Data: {data}")
        
        if data is None:
            return jsonify({
                'error': '请求数据格式错误，需要JSON格式',
                'status': 'error'
            }), 400
        
        question = data.get('question', '')
        print(f"📝 提取的问题: '{question}'")
        
        if not question:
            return jsonify({
                'error': '问题不能为空',
                'status': 'error',
                'received_data': data
            }), 400
        
        print(f"📝 收到问题: {question}")
        
        # 调用csv_ag.py的csv_main函数
        result = csv_ag.csv_main(question)
        
        print(f"✅ 分析完成: {result}")
        
        # 格式化结果
        formatted_result = format_csv_result(result)
        
        return jsonify({
            'question': question,
            'answer': formatted_result,
            'raw_result': result,
            'status': 'success'
        })
        
    except Exception as e:
        error_msg = str(e)
        traceback.print_exc()
        print(f"❌ 处理问题时出错: {error_msg}")
        
        return jsonify({
            'error': error_msg,
            'status': 'error',
            'message': 'CSV问答处理失败'
        }), 500

def format_csv_result(result):
    """格式化CSV分析结果"""
    if not result:
        return "抱歉，未能从CSV数据中找到相关信息。"
    
    formatted_text = "📊 **CSV数据分析结果**\n\n"
    
    for i, item in enumerate(result, 1):
        if isinstance(item, dict):
            for key, value in item.items():
                formatted_text += f"### {key}\n\n"
                
                if isinstance(value, dict):
                    # 如果value是字典，格式化输出
                    if 'output' in value:
                        formatted_text += str(value['output']) + "\n\n"
                    else:
                        formatted_text += str(value) + "\n\n"
                else:
                    formatted_text += str(value) + "\n\n"
        else:
            formatted_text += f"### 分析结果 {i}\n\n"
            formatted_text += str(item) + "\n\n"
    
    return formatted_text

if __name__ == '__main__':
    print("🚀 启动CSV问答服务器...")
    print("📡 服务地址: http://localhost:5001")
    print("🔍 健康检查: http://localhost:5001/health")
    print("💬 问答接口: POST http://localhost:5001/ask")
    
    app.run(host='0.0.0.0', port=5001, debug=True)
