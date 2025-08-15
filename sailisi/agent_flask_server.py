import sys
import os
from flask import Flask, request, jsonify
from flask_cors import CORS

# 添加agent.py所在目录到路径
agent_path = os.path.join(os.path.dirname(__file__), 'smart_factory_kg', 'sailisi_V1')
sys.path.append(agent_path)

app = Flask(__name__)
CORS(app)

# 全局变量存储agent实例
qa_instance = None
agent_main_func = None
AGENT_AVAILABLE = False

def initialize_agent():
    """初始化agent模块"""
    global qa_instance, agent_main_func, AGENT_AVAILABLE
    
    try:
        print("🔄 正在初始化agent模块...")
        
        # 导入agent模块
        from agent import qa, agent_main
        
        qa_instance = qa
        agent_main_func = agent_main
        AGENT_AVAILABLE = True
        
        print("✅ Agent模块初始化成功")
        print(f"📊 数据库Schema已加载:")
        print(f"   - 节点标签: {len(qa_instance.labels)} 个")
        print(f"   - 关系类型: {len(qa_instance.relationships)} 个") 
        print(f"   - 属性名: {len(qa_instance.properties)} 个")
        
        return True
        
    except Exception as e:
        print(f"❌ Agent模块初始化失败: {e}")
        AGENT_AVAILABLE = False
        return False

@app.route('/api/knowledge', methods=['POST'])
def knowledge_qa():
    """智能问答接口 - 直接调用agent.py"""
    global agent_main_func, AGENT_AVAILABLE
    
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
        answer = agent_main_func(user_input)
        
        if answer is None:
            return jsonify({
                "code": 400,
                "error": "收到退出指令或处理失败"
            }), 400
        
        print(f"📝 回答: {answer[:100]}...")
        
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
    global qa_instance, AGENT_AVAILABLE
    
    status = "healthy" if AGENT_AVAILABLE else "unhealthy"
    message = "Agent模块正常" if AGENT_AVAILABLE else "Agent模块不可用"
    
    info = {}
    if AGENT_AVAILABLE and qa_instance:
        info = {
            "neo4j_connected": True,
            "labels_count": len(qa_instance.labels),
            "relationships_count": len(qa_instance.relationships),
            "properties_count": len(qa_instance.properties)
        }
    
    return jsonify({
        "status": status,
        "service": "agent_flask_server",
        "agent_available": AGENT_AVAILABLE,
        "message": message,
        "info": info
    })

@app.route('/', methods=['GET'])
def root():
    """根路径"""
    global AGENT_AVAILABLE
    
    return jsonify({
        "service": "Agent Flask 智能问答服务",
        "version": "1.0.0",
        "agent_available": AGENT_AVAILABLE,
        "description": "直接调用agent.py的完整知识图谱问答功能",
        "endpoints": [
            "/api/knowledge (POST) - 智能问答",
            "/api/refresh (POST) - 刷新历史",
            "/api/health (GET) - 健康检查"
        ]
    })

@app.route('/api/test', methods=['GET'])
def test_agent():
    """测试agent连接"""
    global agent_main_func, AGENT_AVAILABLE
    
    try:
        if not AGENT_AVAILABLE:
            return jsonify({
                "success": False,
                "message": "Agent模块不可用"
            })
        
        # 测试一个简单问题
        test_question = "你好"
        answer = agent_main_func(test_question)
        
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

@app.route('/api/schema', methods=['GET'])
def get_schema():
    """获取数据库Schema信息"""
    global qa_instance, AGENT_AVAILABLE
    
    if not AGENT_AVAILABLE or not qa_instance:
        return jsonify({
            "success": False,
            "message": "Agent模块不可用"
        })
    
    return jsonify({
        "success": True,
        "schema": {
            "labels": qa_instance.labels,
            "relationships": qa_instance.relationships,
            "properties": qa_instance.properties
        }
    })

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 启动Agent Flask智能问答服务")
    print("=" * 60)
    
    # 初始化agent模块
    success = initialize_agent()
    
    print(f"📡 服务地址: http://localhost:83")
    print(f"🔗 Agent模块状态: {'✅ 可用' if success else '❌ 不可用'}")
    print("🔗 API接口:")
    print("  - POST /api/knowledge - 智能问答")
    print("  - POST /api/refresh - 刷新历史")
    print("  - GET /api/health - 健康检查")
    print("  - GET /api/test - 测试agent")
    print("  - GET /api/schema - 获取数据库Schema")
    print("=" * 60)
    
    if not success:
        print("⚠️  警告: Agent模块不可用，请检查:")
        print("  1. Neo4j数据库连接")
        print("  2. agent.py文件路径")
        print("  3. 相关依赖安装")
        print("=" * 60)
    
    app.run(host='0.0.0.0', port=83, debug=True, threaded=True)
