from flask import Flask, request, jsonify
from flask_cors import CORS
from langchain_openai import ChatOpenAI
import json

app = Flask(__name__)
CORS(app)

# 初始化大模型
try:
    llm = ChatOpenAI(
        model_name="deepseek-ai/DeepSeek-V3",
        openai_api_key="sk-joyiukvlkwsxvbxliqzepnxawudighulwwuddeahlypadkvq",
        base_url="https://api.siliconflow.cn/v1",
        streaming=False,
        top_p=0.7,
        temperature=0.7
    )
    AI_AVAILABLE = True
    print("✅ AI模型初始化成功")
except Exception as e:
    print(f"❌ AI模型初始化失败: {e}")
    AI_AVAILABLE = False

class SmartQA:
    def __init__(self):
        self.knowledge_base = {
            "供应商": ["供应商包括零部件供应商、原材料供应商、设备供应商等，主要合作伙伴有博世、大陆集团、法雷奥等知名企业。"],
            "设备": ["工厂设备包括生产线设备、检测设备、物流设备等，目前运行状态良好，定期进行维护保养。"],
            "生产": ["生产计划根据订单需求制定，采用精益生产模式，注重质量控制和效率提升。"],
            "质量": ["质量控制标准严格按照ISO9001体系执行，包括原材料检验、过程控制、成品检测等环节。"],
            "故障": ["设备故障处理流程：发现问题→停机检查→故障诊断→维修处理→功能测试→恢复生产。"],
            "库存": ["库存管理采用JIT（准时制）模式，保持合理库存水平，避免积压和缺料风险。"]
        }
    
    def get_knowledge_answer(self, question):
        """基于知识库的快速回答"""
        question_lower = question.lower()
        
        for keyword, answers in self.knowledge_base.items():
            if keyword in question or any(k in question_lower for k in [keyword.lower()]):
                return answers[0]
        
        return None
    
    def get_ai_answer(self, question):
        """使用AI模型回答"""
        if not AI_AVAILABLE:
            return "抱歉，AI服务暂时不可用，请稍后再试。"
        
        try:
            prompt = f"""
你是一个工厂智能问答助手，专门回答工业生产、设备管理、供应链、质量控制等相关问题。

用户问题：{question}

请提供专业、准确的回答，要求：
1. 回答要专业且实用
2. 如果涉及具体操作，请给出步骤
3. 语言简洁明了
4. 如果问题超出工厂管理范围，请礼貌说明

请直接回答，不要添加多余的说明。
"""
            
            response = llm.invoke(prompt)
            return response.content.strip()
            
        except Exception as e:
            print(f"AI回答失败: {e}")
            return f"AI处理出现问题，请稍后再试。错误信息：{str(e)}"
    
    def answer_question(self, question):
        """智能问答主函数"""
        if not question or not question.strip():
            return "请输入您的问题。"
        
        # 首先尝试知识库快速回答
        knowledge_answer = self.get_knowledge_answer(question)
        if knowledge_answer:
            return knowledge_answer
        
        # 如果知识库没有匹配，使用AI回答
        return self.get_ai_answer(question)

# 创建问答实例
qa_instance = SmartQA()

@app.route('/api/knowledge', methods=['POST'])
def knowledge_qa():
    """智能问答接口"""
    try:
        data = request.json
        user_input = data.get('query', '')
        
        if not user_input:
            return jsonify({
                "code": 400,
                "error": "No query text provided"
            }), 400
        
        print(f"🤖 收到问题: {user_input}")
        
        # 调用智能问答系统
        answer = qa_instance.answer_question(user_input)
        
        print(f"📝 回答: {answer[:100]}...")
        
        return jsonify({
            "code": 200,
            "message": "处理成功",
            "answer": answer,
            "query": user_input,
            "ai_enabled": AI_AVAILABLE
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
        "service": "smart_flask_server",
        "ai_enabled": AI_AVAILABLE,
        "message": f"服务运行正常，AI功能{'已启用' if AI_AVAILABLE else '未启用'}"
    })

@app.route('/', methods=['GET'])
def root():
    """根路径"""
    return jsonify({
        "service": "智能Flask问答服务",
        "version": "2.0.0",
        "ai_enabled": AI_AVAILABLE,
        "features": [
            "知识库快速问答",
            "AI智能回答",
            "工厂管理专业知识"
        ],
        "endpoints": [
            "/api/knowledge (POST) - 智能问答",
            "/api/refresh (POST) - 刷新历史",
            "/api/health (GET) - 健康检查"
        ]
    })

@app.route('/api/test', methods=['GET'])
def test_qa():
    """测试问答功能"""
    try:
        test_questions = [
            "供应商有哪些？",
            "设备故障如何处理？",
            "生产计划如何制定？"
        ]
        
        results = []
        for question in test_questions:
            answer = qa_instance.answer_question(question)
            results.append({
                "question": question,
                "answer": answer[:100] + "..." if len(answer) > 100 else answer
            })
        
        return jsonify({
            "success": True,
            "test_results": results,
            "ai_enabled": AI_AVAILABLE,
            "message": "测试完成"
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "message": "测试失败"
        })

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 启动智能Flask问答服务")
    print("=" * 60)
    print(f"📡 服务地址: http://localhost:83")
    print(f"🤖 AI功能: {'✅ 已启用' if AI_AVAILABLE else '❌ 未启用'}")
    print("🔗 API接口:")
    print("  - POST /api/knowledge - 智能问答")
    print("  - POST /api/refresh - 刷新历史")
    print("  - GET /api/health - 健康检查")
    print("  - GET /api/test - 测试问答")
    print("=" * 60)
    print("💡 功能特点:")
    print("  - 知识库快速匹配")
    print("  - AI智能回答")
    print("  - 工厂管理专业知识")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=83, debug=True, threaded=True)

