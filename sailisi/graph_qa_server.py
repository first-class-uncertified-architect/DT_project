# -*- coding: utf-8 -*-
"""
Graph知识图谱问答HTTP服务器
基于agent.py的知识图谱问答功能，提供RESTful API接口
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import traceback
import time
import json
from langchain_openai import ChatOpenAI
from neo4j import GraphDatabase
import re

app = Flask(__name__)
CORS(app)  # 允许跨域访问

# 初始化大模型
llm = ChatOpenAI(
    model_name="deepseek-ai/DeepSeek-V3",
    openai_api_key="sk-joyiukvlkwsxvbxliqzepnxawudighulwwuddeahlypadkvq",
    base_url="https://api.siliconflow.cn/v1",
    streaming=False,
    top_p=0.7
)

# Neo4j配置
NEO4J_URI = "bolt://192.168.200.47:7687"
NEO4J_USER = "neo4j"
NEO4J_PASS = "idt123456"

def _new_driver():
    """创建Neo4j驱动"""
    return GraphDatabase.driver(
        NEO4J_URI,
        auth=(NEO4J_USER, NEO4J_PASS),
        encrypted=False,
        connection_timeout=8,
        max_connection_pool_size=10
    )

def _verify_with_retry(driver, retries=5, delay=1.5):
    """重试连接验证"""
    last = None
    for _ in range(retries):
        try:
            driver.verify_connectivity()
            return
        except Exception as e:
            last = e
            time.sleep(delay)
    raise last

class KGQA:
    def __init__(self):
        """初始化知识图谱问答系统"""
        try:
            self.driver = _new_driver()
            _verify_with_retry(self.driver)
            self.labels = self.get_labels()
            self.relationships = self.get_relationships()
            self.properties = self.get_properties()
            print("✅ 知识图谱问答系统初始化成功")
        except Exception as e:
            print(f"❌ 知识图谱问答系统初始化失败: {e}")
            raise

    def close(self):
        """关闭数据库连接"""
        try:
            if self.driver:
                self.driver.close()
        except:
            pass

    def get_labels(self):
        """获取所有节点标签"""
        try:
            with self.driver.session() as session:
                result = session.run("CALL db.labels()")
                return [record["label"] for record in result]
        except Exception as e:
            print(f"获取标签失败: {e}")
            return []

    def get_relationships(self):
        """获取所有关系类型"""
        try:
            with self.driver.session() as session:
                result = session.run("CALL db.relationshipTypes()")
                return [record["relationshipType"] for record in result]
        except Exception as e:
            print(f"获取关系类型失败: {e}")
            return []

    def get_properties(self):
        """获取所有属性键"""
        try:
            with self.driver.session() as session:
                result = session.run("CALL db.propertyKeys()")
                return [record["propertyKey"] for record in result]
        except Exception as e:
            print(f"获取属性键失败: {e}")
            return []

    def extract_entities(self, question):
        """从问题中提取实体"""
        prompt = f"""
你是实体识别助手，请从下面的问题中提取出与汽车质量知识图谱相关的关键实体（如零部件名称、故障现象等）。

问题：{question}

返回格式：["实体1", "实体2", ...]，不带注释、不带其他内容。
"""
        try:
            response = llm.invoke(prompt)
            entities = json.loads(response.content.strip())
            return entities if isinstance(entities, list) else []
        except Exception as e:
            print(f"实体提取失败: {e}")
            return []

    def generate_cypher(self, question, entities=None):
        """生成Cypher查询语句"""
        schema_info = f"""
数据库Schema:
节点标签: {', '.join(self.labels)}
关系类型: {', '.join(self.relationships)}
属性名: {', '.join(self.properties)}
"""
        entity_filter = f"\n实体相关关键词: {', '.join(entities)}" if entities else ""

        prompt = f"""
        你是一个Neo4j知识图谱专家。请把用户问题转换为**可直接运行且鲁棒**的Cypher，遵守以下强规则：

        [数据库Schema]
        {schema_info}
        {entity_filter}

        [强规则]
        - 不要假设固定的节点标签！优先用 (n) 匹配任意标签，再用 keys(n) 判断属性是否存在；
        - 人名/零件名等记录，常见属性名包含：姓名、名称、编号；部门字段可能是：部门、所在部门、部门名称；
        - 查询"属于哪个部门/什么部门"时，用如下安全写法：
          MATCH (n)
          WHERE (('姓名' IN keys(n) AND n.姓名 = '某人') OR ('名称' IN keys(n) AND n.名称 = '某人'))
          RETURN labels(n) AS 标签, coalesce(n.部门, n.所在部门, n.部门名称) AS 部门, coalesce(n.姓名, n.名称) AS 姓名
        - 若问题包含"包含/关键词/模糊"，再使用 CONTAINS 做模糊匹配；
        - 仅输出**一条**Cypher语句，不要任何解释。

        问题: "{question}"
        """
        
        try:
            response = llm.invoke(prompt)
            cypher_query = response.content.strip()
            
            # 清理Cypher查询（移除代码块标记）
            if cypher_query.startswith("```") and cypher_query.endswith("```"):
                cypher_query = cypher_query[3:-3].strip()
                if cypher_query.lower().startswith("cypher"):
                    cypher_query = cypher_query[6:].strip()
            
            return cypher_query
        except Exception as e:
            print(f"Cypher生成失败: {e}")
            raise

    def query_neo4j(self, cypher_query):
        """执行Neo4j查询"""
        try:
            with self.driver.session() as session:
                result = session.run(cypher_query)
                return [record.data() for record in result]
        except Exception as e:
            print(f"Neo4j查询失败: {e}")
            return [{"error": str(e)}]

    def generate_answer(self, question, records):
        """生成自然语言回答"""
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
            print(f"回答生成失败: {e}")
            return "抱歉，生成回答时出现错误。"

    def answer(self, question):
        """完整的问答流程"""
        try:
            # 1. 提取实体
            entities = self.extract_entities(question)
            print(f"[提取的实体] {entities}")
            
            # 2. 生成Cypher查询
            cypher = self.generate_cypher(question, entities)
            print(f"[生成的Cypher查询] {cypher}")
            
            # 3. 执行查询
            results = self.query_neo4j(cypher)
            print(f"[查询结果] {results}")
            
            # 4. 生成回答
            if results and isinstance(results, list) and len(results) > 0:
                # 检查是否有错误
                if len(results) == 1 and "error" in results[0]:
                    return f"查询执行出错：{results[0]['error']}"
                else:
                    answer = self.generate_answer(question, results)
                    return answer
            else:
                return "没有查询到相关信息。"

        except Exception as e:
            print(f"问答过程出错: {e}")
            traceback.print_exc()
            return f"处理问题时出现错误：{str(e)}"

# 全局KGQA实例
try:
    qa_instance = KGQA()
    print("✅ 全局KGQA实例创建成功")
except Exception as e:
    print(f"❌ 全局KGQA实例创建失败: {e}")
    qa_instance = None

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    try:
        if qa_instance is None:
            return jsonify({
                'status': 'unhealthy',
                'error': 'KGQA实例未初始化',
                'message': 'Graph问答服务初始化失败'
            }), 500
        
        # 测试数据库连接
        test_labels = qa_instance.get_labels()
        
        return jsonify({
            'status': 'healthy',
            'neo4j_connected': True,
            'labels_count': len(test_labels),
            'relationships_count': len(qa_instance.relationships),
            'properties_count': len(qa_instance.properties),
            'message': 'Graph问答服务运行正常'
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'message': 'Graph问答服务健康检查失败'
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
        
        if qa_instance is None:
            return jsonify({
                'error': 'Graph问答服务未初始化',
                'status': 'error'
            }), 500
        
        print(f"📝 收到Graph问答问题: {question}")
        
        # 调用知识图谱问答
        result = qa_instance.answer(question)
        
        print(f"✅ Graph问答完成: {result}")
        
        # 格式化结果
        formatted_result = format_graph_result(result)
        
        return jsonify({
            'question': question,
            'answer': formatted_result,
            'raw_result': result,
            'status': 'success'
        })
        
    except Exception as e:
        error_msg = str(e)
        traceback.print_exc()
        print(f"❌ 处理Graph问答时出错: {error_msg}")
        
        return jsonify({
            'error': error_msg,
            'status': 'error',
            'message': 'Graph问答处理失败'
        }), 500

def format_graph_result(result):
    """格式化Graph问答结果"""
    if not result:
        return "抱歉，未能从知识图谱中找到相关信息。"
    
    # 如果结果已经是格式化的字符串，直接返回
    if isinstance(result, str):
        return f"🧠 **Knowledge Graph分析结果**\n\n{result}"
    
    # 如果是其他格式，转换为字符串
    formatted_text = "🧠 **Knowledge Graph分析结果**\n\n"
    formatted_text += str(result)
    
    return formatted_text

@app.route('/schema', methods=['GET'])
def get_schema():
    """获取数据库Schema信息"""
    try:
        if qa_instance is None:
            return jsonify({
                'error': 'Graph问答服务未初始化',
                'status': 'error'
            }), 500
        
        return jsonify({
            'labels': qa_instance.labels,
            'relationships': qa_instance.relationships,
            'properties': qa_instance.properties,
            'status': 'success'
        })
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

@app.route('/test', methods=['POST'])
def test_cypher():
    """测试Cypher查询接口"""
    try:
        data = request.get_json()
        if not data or 'cypher' not in data:
            return jsonify({
                'error': '请提供cypher查询语句',
                'status': 'error'
            }), 400
        
        if qa_instance is None:
            return jsonify({
                'error': 'Graph问答服务未初始化',
                'status': 'error'
            }), 500
        
        cypher = data['cypher']
        results = qa_instance.query_neo4j(cypher)
        
        return jsonify({
            'cypher': cypher,
            'results': results,
            'count': len(results) if results else 0,
            'status': 'success'
        })
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

if __name__ == '__main__':
    print("🚀 启动Graph知识图谱问答服务器...")
    print("📡 服务地址: http://localhost:5002")
    print("🔍 健康检查: http://localhost:5002/health")
    print("💬 问答接口: POST http://localhost:5002/ask")
    print("📊 Schema接口: GET http://localhost:5002/schema")
    print("🧪 测试接口: POST http://localhost:5002/test")
    
    try:
        app.run(host='0.0.0.0', port=5002, debug=True)
    finally:
        # 确保在服务器关闭时清理连接
        if qa_instance:
            qa_instance.close()









