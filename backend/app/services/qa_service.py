from datetime import datetime
from typing import Dict, Any
from ..models.chat import ChatMessage, QAResponse

class QAService:
    """智能问答服务"""
    
    def __init__(self):
        # AI响应知识库
        self._ai_responses = {
            "设备故障": {
                "answer": "设备故障通常由以下原因引起：\n1. 温度过高\n2. 压力异常\n3. 机械磨损\n4. 电气故障\n\n建议立即检查设备运行参数，必要时联系技术支持。",
                "confidence": 0.85
            },
            "维护": {
                "answer": "设备维护建议：\n1. 定期检查润滑油\n2. 清洁设备表面\n3. 校准传感器\n4. 更新固件\n5. 检查紧固件\n\n建议制定定期维护计划。",
                "confidence": 0.90
            },
            "性能": {
                "answer": "设备性能优化：\n1. 调整运行参数\n2. 优化工作流程\n3. 升级硬件配置\n4. 数据分析优化\n5. 预测性维护\n\n通过数据分析可以进一步提升性能。",
                "confidence": 0.88
            },
            "温度": {
                "answer": "温度相关问题：\n1. 检查冷却系统\n2. 清理散热器\n3. 调整环境温度\n4. 监控温度趋势\n\n温度异常可能影响设备寿命。",
                "confidence": 0.82
            },
            "压力": {
                "answer": "压力相关问题：\n1. 检查压力传感器\n2. 校准压力表\n3. 检查管路系统\n4. 调整压力参数\n\n压力异常可能导致设备损坏。",
                "confidence": 0.80
            }
        }
    
    def process_chat_message(self, message: ChatMessage) -> ChatMessage:
        """处理聊天消息并返回AI响应"""
        # 分析用户输入，匹配最佳响应
        response_data = self._analyze_message(message.text)
        
        # 创建AI响应消息
        ai_response = ChatMessage(
            id=message.id + 1,
            type="assistant",
            text=response_data["answer"],
            time=datetime.now().strftime("%H:%M"),
            is_typing=False
        )
        
        return ai_response
    
    def _analyze_message(self, text: str) -> Dict[str, Any]:
        """分析消息内容，返回最佳匹配的响应"""
        text_lower = text.lower()
        
        # 关键词匹配
        for keyword, response in self._ai_responses.items():
            if keyword in text_lower:
                return response
        
        # 默认响应
        return {
            "answer": f"感谢您的提问！关于\"{text}\"，我为您提供以下建议：\n\n1. 首先检查设备运行状态\n2. 查看相关操作手册\n3. 联系技术支持团队\n4. 记录问题详情\n\n如果您需要更详细的帮助，请提供更多具体信息。",
            "confidence": 0.70
        }
    
    def get_qa_response(self, question: str) -> QAResponse:
        """获取问答响应"""
        response_data = self._analyze_message(question)
        
        return QAResponse(
            question=question,
            answer=response_data["answer"],
            confidence=response_data["confidence"]
        )
    
    def add_knowledge(self, keyword: str, answer: str, confidence: float = 0.8):
        """添加新的知识条目"""
        self._ai_responses[keyword] = {
            "answer": answer,
            "confidence": confidence
        }
    
    def get_knowledge_base(self) -> Dict[str, Any]:
        """获取知识库内容"""
        return self._ai_responses
