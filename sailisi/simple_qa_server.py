from flask import Flask, request, jsonify
from flask_cors import CORS
from langchain_openai import ChatOpenAI
import json
import time

app = Flask(__name__)
CORS(app)

# 初始化大模型
llm = ChatOpenAI(
    model_name="deepseek-ai/DeepSeek-V3",
    openai_api_key="sk-joyiukvlkwsxvbxliqzepnxawudighulwwuddeahlypadkvq",
    base_url="https://api.siliconflow.cn/v1",
    streaming=False,
    top_p=0.7
)

class MockKGQA:
    def __init__(self):
        print("🔧 启动简化版智能问答服务")
        print("✅ 模拟知识图谱问答系统已启动")
        
        # 模拟数据库Schema
        self.labels = ["零部件", "故障", "供应商", "部门", "人员"]
        self.relationships = ["属于", "导致", "负责", "包含"]
        self.properties = ["名称", "描述", "编号", "状态", "部门"]

    def extract_entities(self, question):
        """提取实体"""
        prompt = f"""
你是实体识别助手，请从下面的问题中提取出与汽车质量知识图谱相关的关键实体（如零部件名称、故障现象等）。

问题：{question}

返回格式：["实体1", "实体2", ...]，不带注释、不带其他内容。
"""
        try:
            response = llm.invoke(prompt)
            entities = json.loads(response.content.strip())
            return entities if isinstance(entities, list) else []
        except:
            # 如果AI解析失败，使用简单的关键词提取
            keywords = ["发动机", "变速箱", "刹车", "轮胎", "故障", "质量"]
            extracted = [kw for kw in keywords if kw in question]
            return extracted if extracted else ["零部件"]

    def generate_cypher(self, question, entities=None):
        """生成Cypher查询"""
        schema_info = f"""
数据库Schema:
节点标签: {', '.join(self.labels)}
关系类型: {', '.join(self.relationships)}
属性名: {', '.join(self.properties)}
"""
        entity_filter = f"\n实体相关关键词: {', '.join(entities)}" if entities else ""

        prompt = f"""
你是一个Neo4j知识图谱专家。请根据下面的数据库Schema和实体关键词，将用户的问题转换为Cypher查询语句。

{schema_info}
{entity_filter}

要求：
- 所有节点属性使用中文字段名（如 名称、描述），不要使用英文字段如 name、type；
- 当问题包含"包含""关键词""模糊"等意思时，请使用 CONTAINS 模糊查询；
- 推荐查询结构如：MATCH (n:零部件) WHERE n.名称 CONTAINS '关键词'
- 仅输出Cypher查询语句，不要输出任何说明文字。

问题: "{question}"
"""
        try:
            response = llm.invoke(prompt)
            cypher_query = response.content.strip()
            if cypher_query.startswith("```") and cypher_query.endswith("```"):
                cypher_query = cypher_query[3:-3].strip()
                if cypher_query.lower().startswith("cypher"):
                    cypher_query = cypher_query[6:].strip()
            return cypher_query
        except Exception as e:
            print(f"大模型生成Cypher失败: {e}")
            return "MATCH (n:零部件) RETURN n LIMIT 5"

    def query_mock_data(self, cypher_query):
        """模拟数据库查询结果"""
        print(f"🔍 模拟执行Cypher查询: {cypher_query}")
        
        # 根据查询内容返回模拟数据
        if "零部件" in cypher_query:
            return [
                {"名称": "发动机", "描述": "汽车动力系统核心部件", "状态": "正常"},
                {"名称": "变速箱", "描述": "传动系统重要组件", "状态": "正常"},
                {"名称": "刹车系统", "描述": "安全制动装置", "状态": "正常"}
            ]
        elif "故障" in cypher_query:
            return [
                {"故障类型": "发动机异响", "原因": "零件磨损", "解决方案": "更换零件"},
                {"故障类型": "变速箱漏油", "原因": "密封圈老化", "解决方案": "更换密封圈"}
            ]
        else:
            return [
                {"查询结果": "找到相关数据", "数量": 3, "状态": "正常"}
            ]

    def generate_answer(self, question, records):
        """生成最终答案"""
        result_text = json.dumps(records, ensure_ascii=False)
        prompt = f"""
你是一个汽车知识图谱问答助手，请根据以下问题和查询结果生成自然语言回答。
注意！！你的回答只能从给你的数据中提取，不能超出数据范围。

问题：{question}
查询结果：{result_text}

回答要求：
- 回答必须是**一句完整的陈述句**；
- 回答中必须有主语；
- 请使用自然语言连贯表达查询结果，不使用项目符号、不列举、不使用列表；
- 回答应简洁、清晰，用中文描述，不带代码、不带说明文字、不带引号。

仅输出一句自然语言回答，不需要其他任何说明。
"""
        try:
            response = llm.invoke(prompt)
            return response.content.strip()
        except Exception as e:
            print(f"生成回答失败: {e}")
            return "根据查询结果，系统找到了相关信息。"

    def answer(self, question):
        """处理问答"""
        try:
            print(f"\n🤖 处理问题: {question}")
            
            entities = self.extract_entities(question)
            print(f"🔍 提取的实体: {entities}")
            
            cypher = self.generate_cypher(question, entities)
            print(f"📝 生成的Cypher查询: {cypher}")
            
            results = self.query_mock_data(cypher)
            print(f"📊 查询结果: {results}")
            
            if results and isinstance(results, list):
                answer = self.generate_answer(question, results)
                return answer
            else:
                return "没有查询到相关信息。"

        except Exception as e:
            return f"处理失败: {e}"

# 创建问答实例
qa_instance = MockKGQA()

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
        
        # 调用问答系统
        answer = qa_instance.answer(user_input)
        
        return jsonify({
            "code": 200,
            "message": "处理成功",
            "answer": answer,
            "query": user_input
        })
        
    except Exception as e:
        return jsonify({
            "code": 500,
            "error": str(e)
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
        "service": "simple_qa_server",
        "message": "服务运行正常"
    })

@app.route('/', methods=['GET'])
def root():
    """根路径"""
    return jsonify({
        "service": "简化版智能问答服务",
        "version": "1.0.0",
        "endpoints": [
            "/api/knowledge (POST) - 智能问答",
            "/api/refresh (POST) - 刷新历史",
            "/api/health (GET) - 健康检查"
        ]
    })

if __name__ == "__main__":
    print("=" * 50)
    print("🚀 启动简化版智能问答服务")
    print("=" * 50)
    print("📡 服务地址: http://localhost:83")
    print("🔗 API接口:")
    print("  - POST /api/knowledge - 智能问答")
    print("  - POST /api/refresh - 刷新历史")
    print("  - GET /api/health - 健康检查")
    print("=" * 50)
    
    app.run(host='0.0.0.0', port=83, debug=True, threaded=True)
