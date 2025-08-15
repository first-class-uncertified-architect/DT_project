import httpx
import json
from typing import Dict, Any, Optional
from ..models.chat import ChatMessage, QAResponse

class SailisiQAService:
    """赛力斯智能问答服务 - 集成sailisi API"""
    
    def __init__(self):
        self.base_url = "http://192.168.200.47:83"  # sailisi API地址
        self.timeout = 30.0  # 30秒超时
        
    async def _make_request(self, endpoint: str, data: Dict[str, Any] = None) -> Dict[str, Any]:
        """发送HTTP请求到sailisi API"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                if data:
                    response = await client.post(f"{self.base_url}{endpoint}", json=data)
                else:
                    response = await client.get(f"{self.base_url}{endpoint}")
                
                if response.status_code == 200:
                    return response.json()
                else:
                    raise Exception(f"API请求失败: {response.status_code} - {response.text}")
                    
        except httpx.TimeoutException:
            raise Exception("请求超时，请检查sailisi服务是否正常运行")
        except httpx.ConnectError:
            raise Exception("无法连接到sailisi服务，请检查网络连接")
        except Exception as e:
            raise Exception(f"请求失败: {str(e)}")
    
    async def chat_with_knowledge(self, question: str) -> Dict[str, Any]:
        """调用sailisi知识图谱问答API"""
        try:
            data = {"query": question}
            result = await self._make_request("/api/knowledge", data)
            return result
        except Exception as e:
            # 如果sailisi API不可用，返回错误信息
            return {
                "error": f"sailisi API调用失败: {str(e)}",
                "suggestion": "请检查sailisi服务是否正常运行"
            }
    
    async def refresh_history(self) -> Dict[str, Any]:
        """刷新对话历史"""
        try:
            result = await self._make_request("/api/refresh")
            return result
        except Exception as e:
            return {
                "error": f"刷新历史失败: {str(e)}"
            }
    
    async def process_chat_message(self, message: ChatMessage) -> ChatMessage:
        """处理聊天消息"""
        try:
            # 调用sailisi API
            result = await self.chat_with_knowledge(message.text)
            
            # 创建AI响应消息
            ai_response = ChatMessage(
                id=message.id + 1,
                type="assistant",
                text=result.get("answer", "抱歉，暂时无法回答您的问题"),
                time=message.time,
                is_typing=False
            )
            
            return ai_response
            
        except Exception as e:
            # 返回错误响应
            error_response = ChatMessage(
                id=message.id + 1,
                type="assistant",
                text=f"系统错误: {str(e)}",
                time=message.time,
                is_typing=False
            )
            return error_response
    
    async def get_qa_response(self, question: str) -> QAResponse:
        """获取问答响应"""
        try:
            result = await self.chat_with_knowledge(question)
            
            return QAResponse(
                question=question,
                answer=result.get("answer", "抱歉，暂时无法回答您的问题"),
                confidence=result.get("confidence", 0.0)
            )
            
        except Exception as e:
            return QAResponse(
                question=question,
                answer=f"系统错误: {str(e)}",
                confidence=0.0
            )
    
    async def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        try:
            # 尝试连接sailisi API
            result = await self._make_request("/api/refresh")
            return {
                "status": "healthy",
                "service": "sailisi_qa",
                "message": "sailisi API连接正常"
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "service": "sailisi_qa",
                "error": str(e),
                "message": "sailisi API连接失败"
            }

