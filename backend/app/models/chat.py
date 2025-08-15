from pydantic import BaseModel
from typing import Optional

class ChatMessage(BaseModel):
    """聊天消息数据模型"""
    id: int
    type: str  # user, assistant
    text: str
    time: str
    is_typing: bool = False

class QAResponse(BaseModel):
    """智能问答响应模型"""
    question: str
    answer: str
    confidence: float

class ChatRequest(BaseModel):
    """聊天请求模型"""
    message: str
    user_id: Optional[str] = None
