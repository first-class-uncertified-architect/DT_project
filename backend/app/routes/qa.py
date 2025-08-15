from fastapi import APIRouter, HTTPException
from ..models.chat import ChatMessage, QAResponse
from ..services.qa_service import QAService
from ..services.sailisi_qa_service import SailisiQAService

router = APIRouter(prefix="/api/qa", tags=["智能问答"])

# 创建服务实例
qa_service = QAService()
sailisi_qa_service = SailisiQAService()

@router.post("/chat")
async def chat_with_ai(message: ChatMessage):
    """智能问答聊天接口"""
    try:
        return qa_service.process_chat_message(message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理聊天消息失败: {str(e)}")

@router.post("/sailisi/chat")
async def chat_with_sailisi(message: ChatMessage):
    """赛力斯智能问答聊天接口"""
    try:
        return await sailisi_qa_service.process_chat_message(message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"赛力斯API调用失败: {str(e)}")

@router.post("/ask")
async def ask_question(question: str):
    """直接提问接口"""
    try:
        return qa_service.get_qa_response(question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理问题失败: {str(e)}")

@router.post("/sailisi/ask")
async def ask_sailisi_question(question: str):
    """赛力斯直接提问接口"""
    try:
        return await sailisi_qa_service.get_qa_response(question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"赛力斯API调用失败: {str(e)}")

@router.post("/sailisi/refresh")
async def refresh_sailisi_history():
    """刷新赛力斯对话历史"""
    try:
        return await sailisi_qa_service.refresh_history()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"刷新历史失败: {str(e)}")

@router.get("/sailisi/health")
async def check_sailisi_health():
    """检查赛力斯API健康状态"""
    try:
        return await sailisi_qa_service.health_check()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"健康检查失败: {str(e)}")

@router.get("/knowledge")
async def get_knowledge_base():
    """获取知识库内容"""
    try:
        return qa_service.get_knowledge_base()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取知识库失败: {str(e)}")

@router.post("/knowledge")
async def add_knowledge(keyword: str, answer: str, confidence: float = 0.8):
    """添加知识条目"""
    try:
        qa_service.add_knowledge(keyword, answer, confidence)
        return {"message": "知识条目添加成功", "keyword": keyword}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"添加知识条目失败: {str(e)}")

@router.get("/suggestions")
async def get_suggestions():
    """获取常见问题建议"""
    try:
        knowledge_base = qa_service.get_knowledge_base()
        suggestions = [
            {
                "question": f"关于{keyword}的问题",
                "keyword": keyword,
                "confidence": response["confidence"]
            }
            for keyword, response in knowledge_base.items()
        ]
        return {"suggestions": suggestions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取建议失败: {str(e)}")
