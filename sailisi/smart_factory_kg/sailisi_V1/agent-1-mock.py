from langchain_openai import ChatOpenAI
import json
import re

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
        print("🔧 使用模拟模式 - 不连接Neo4j数据库")
        print("✅ 模拟知识图谱问答系统已启动")
        
        # 模拟数据库Schema
        self.labels = ["零部件", "故障", "供应商", "部门", "人员"]
        self.relationships = ["属于", "导致", "负责", "包含"]
        self.properties = ["名称", "描述", "编号", "状态", "部门"]
        
        print(f"📊 模拟节点标签: {self.labels}")
        print(f"🔗 模拟关系类型: {self.relationships}")
        print(f"📝 模拟属性名: {self.properties}")

    def extract_entities(self, question):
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
            # 返回一个简单的模拟查询
            return "MATCH (n:零部件) RETURN n LIMIT 5"

    def query_neo4j(self, cypher_query):
        """模拟Neo4j查询结果"""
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
        try:
            print(f"\n🤖 处理问题: {question}")
            
            entities = self.extract_entities(question)
            print(f"🔍 提取的实体: {entities}")
            
            cypher = self.generate_cypher(question, entities)
            print(f"📝 生成的Cypher查询: {cypher}")
            
            results = self.query_neo4j(cypher)
            print(f"📊 查询结果: {results}")
            
            if results and isinstance(results, list):
                answer = self.generate_answer(question, results)
                return answer
            else:
                return "没有查询到相关信息。"

        except Exception as e:
            return f"处理失败: {e}"

    def close(self):
        print("🔧 模拟模式关闭")

# 创建模拟实例
qa = MockKGQA()
print("✅ 知识图谱问答系统已启动（模拟模式），输入 '退出' 结束程序")

def agent_main(question):
    if question.lower() in ['退出', 'exit', 'quit']:
        print("收到退出指令")
        return None
    
    if not question.strip():
        raise ValueError("问题不能为空")
    
    try:
        answer = qa.answer(question)
        print(f"\n💬 回答: {answer}")
        return answer
    except Exception as e:
        print(f"发生错误: {e}")
        raise e

if __name__ == "__main__":
    try:
        print("\n" + "="*50)
        print("🚀 模拟模式知识图谱问答系统")
        print("="*50)
        print("💡 提示：这个版本不连接真实的Neo4j数据库")
        print("💡 提示：所有查询结果都是模拟数据")
        print("="*50)
        
        while True:
            question = input("\n请输入您的问题：")
            ans = agent_main(question)
            if ans is None:
                break
    except KeyboardInterrupt:
        print("\n程序被中断，正在退出...")
    finally:
        try:
            qa.close()
        except:
            pass
