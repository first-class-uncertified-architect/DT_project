from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/api/knowledge', methods=['POST'])
def knowledge_qa():
    """智能问答接口 - 简化版本"""
    try:
        data = request.json
        user_input = data.get('query', '')
        
        if not user_input:
            return jsonify({
                "code": 400,
                "error": "No query text provided"
            }), 400
        
        print(f"🤖 收到问题: {user_input}")
        
        # 简单的回复逻辑
        answer = f"您的问题是: {user_input}。这是一个测试回复，说明Flask服务正常工作。"
        
        return jsonify({
            "code": 200,
            "message": "处理成功",
            "answer": answer,
            "query": user_input
        })
        
    except Exception as e:
        print(f"❌ 处理失败: {e}")
        return jsonify({
            "code": 500,
            "error": str(e),
            "message": "智能问答处理失败"
        }), 500

@app.route('/api/refresh', methods=['POST'])
def refresh_history():
    """刷新历史记录"""
    return jsonify({
        "code": 200,
        "message": "历史记录已刷新"
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        "status": "healthy",
        "service": "simple_flask_server",
        "message": "服务运行正常"
    })

@app.route('/', methods=['GET'])
def root():
    """根路径"""
    return jsonify({
        "service": "简化Flask智能问答服务",
        "version": "1.0.0",
        "endpoints": [
            "/api/knowledge (POST) - 智能问答",
            "/api/refresh (POST) - 刷新历史",
            "/api/health (GET) - 健康检查"
        ]
    })

if __name__ == "__main__":
    print("=" * 50)
    print("🚀 启动简化Flask智能问答服务")
    print("=" * 50)
    print("📡 服务地址: http://localhost:83")
    print("🔗 API接口:")
    print("  - POST /api/knowledge - 智能问答")
    print("  - POST /api/refresh - 刷新历史")
    print("  - GET /api/health - 健康检查")
    print("=" * 50)
    
    app.run(host='0.0.0.0', port=83, debug=True, threaded=True)
