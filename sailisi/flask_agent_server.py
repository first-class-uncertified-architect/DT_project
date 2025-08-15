import sys
import os
from flask import Flask, request, jsonify
from flask_cors import CORS

# 添加agent.py所在目录到路径
agent_path = os.path.join(os.path.dirname(__file__), 'smart_factory_kg', 'sailisi_V1')
sys.path.append(agent_path)

try:
    # 导入agent模块
    from agent import agent_main, qa
    AGENT_AVAILABLE = True
    print("✅ 成功导入agent模块")
except Exception as e:
    print(f"❌ 导入agent模块失败: {e}")
    AGENT_AVAILABLE = False

app = Flask(__name__)
CORS(app)

@app.route('/api/knowledge', methods=['POST'])
def knowledge_qa():
    """智能问答接口 - 直接调用agent.py"""
    try:
        if not AGENT_AVAILABLE:
            return jsonify({
                "code": 500,
                "error": "Agent模块不可用",
                "message": "请检查Neo4j连接或agent.py文件"
            }), 500
            
        data = request.json
        user_input = data.get('query', '')
        
        if not user_input:
            return jsonify({
                "code": 400,
                "error": "No query text provided"
            }), 400
        
        print(f"🤖 收到问题: {user_input}")
        
        # 直接调用agent_main函数
        answer = agent_main(user_input)
        
        if answer is None:
            return jsonify({
                "code": 400,
                "error": "收到退出指令"
            }), 400
        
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
    status = "healthy" if AGENT_AVAILABLE else "unhealthy"
    message = "Agent模块正常" if AGENT_AVAILABLE else "Agent模块不可用"
    
    return jsonify({
        "status": status,
        "service": "flask_agent_server",
        "agent_available": AGENT_AVAILABLE,
        "message": message
    })

@app.route('/', methods=['GET'])
def root():
    """根路径"""
    return jsonify({
        "service": "Flask Agent 智能问答服务",
        "version": "1.0.0",
        "agent_available": AGENT_AVAILABLE,
        "endpoints": [
            "/api/knowledge (POST) - 智能问答",
            "/api/refresh (POST) - 刷新历史",
            "/api/health (GET) - 健康检查"
        ]
    })

@app.route('/api/test', methods=['GET'])
def test_agent():
    """测试agent连接"""
    try:
        if not AGENT_AVAILABLE:
            return jsonify({
                "success": False,
                "message": "Agent模块不可用"
            })
        
        # 测试一个简单问题
        test_question = "你好"
        answer = agent_main(test_question)
        
        return jsonify({
            "success": True,
            "test_question": test_question,
            "test_answer": answer,
            "message": "Agent测试成功"
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "message": "Agent测试失败"
        })

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 启动Flask Agent智能问答服务")
    print("=" * 60)
    print(f"📡 服务地址: http://localhost:83")
    print(f"🔗 Agent模块状态: {'✅ 可用' if AGENT_AVAILABLE else '❌ 不可用'}")
    print("🔗 API接口:")
    print("  - POST /api/knowledge - 智能问答")
    print("  - POST /api/refresh - 刷新历史")
    print("  - GET /api/health - 健康检查")
    print("  - GET /api/test - 测试agent")
    print("=" * 60)
    
    if not AGENT_AVAILABLE:
        print("⚠️  警告: Agent模块不可用，请检查:")
        print("  1. Neo4j数据库连接")
        print("  2. agent.py文件路径")
        print("  3. 相关依赖安装")
        print("=" * 60)
    
    app.run(host='0.0.0.0', port=83, debug=True, threaded=True)

