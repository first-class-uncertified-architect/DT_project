# -*- coding: utf-8 -*-
"""
CSV问答服务
集成csv_ag.py功能，提供基于CSV数据的智能问答
"""

import sys
import os
from typing import Dict, Any
from datetime import datetime
from ..models.chat import ChatMessage, QAResponse

# 添加sailisi目录到Python路径
sailisi_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 'sailisi')
if sailisi_path not in sys.path:
    sys.path.append(sailisi_path)

class CSVQAService:
    """CSV问答服务"""
    
    def __init__(self):
        self._csv_module = None
        self._initialize_csv_module()
    
    def _initialize_csv_module(self):
        """初始化CSV问答模块"""
        try:
            # 切换到sailisi目录以确保相对路径正确
            original_cwd = os.getcwd()
            sailisi_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 'sailisi')
            os.chdir(sailisi_dir)
            
            # 导入csv_ag模块
            import csv_ag
            self._csv_module = csv_ag
            
            # 恢复原始工作目录
            os.chdir(original_cwd)
            
            print("✅ CSV问答模块初始化成功")
            
        except Exception as e:
            print(f"❌ CSV问答模块初始化失败: {str(e)}")
            self._csv_module = None
    
    async def process_chat_message(self, message: ChatMessage) -> ChatMessage:
        """处理聊天消息并返回CSV分析响应"""
        try:
            if not self._csv_module:
                # 尝试重新初始化
                self._initialize_csv_module()
                
            if not self._csv_module:
                raise Exception("CSV问答模块未初始化")
            
            # 切换到sailisi目录执行查询
            original_cwd = os.getcwd()
            sailisi_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 'sailisi')
            os.chdir(sailisi_dir)
            
            try:
                # 调用csv_main函数进行分析
                results = self._csv_module.csv_main(message.text)
                
                # 格式化响应
                formatted_response = self._format_csv_response(results)
                
            finally:
                # 恢复原始工作目录
                os.chdir(original_cwd)
            
            # 创建AI响应消息
            ai_response = ChatMessage(
                id=message.id + 1,
                type="assistant", 
                text=formatted_response,
                time=datetime.now().strftime("%H:%M"),
                is_typing=False
            )
            
            return ai_response
            
        except Exception as e:
            print(f"❌ CSV问答处理失败: {str(e)}")
            # 返回错误信息
            error_response = ChatMessage(
                id=message.id + 1,
                type="assistant",
                text=f"抱歉，CSV数据分析遇到问题：{str(e)}\n\n请稍后重试或检查数据文件是否存在。",
                time=datetime.now().strftime("%H:%M"),
                is_typing=False
            )
            return error_response
    
    def _format_csv_response(self, results: list) -> str:
        """格式化CSV分析结果"""
        if not results:
            return "抱歉，未能从CSV数据中找到相关信息。"
        
        formatted_text = "📊 **CSV数据分析结果**\n\n"
        
        for i, result in enumerate(results, 1):
            if isinstance(result, dict):
                for key, value in result.items():
                    formatted_text += f"### {key}\n\n"
                    
                    if isinstance(value, dict):
                        # 如果value是字典，格式化输出
                        if 'output' in value:
                            formatted_text += str(value['output']) + "\n\n"
                        else:
                            formatted_text += str(value) + "\n\n"
                    else:
                        formatted_text += str(value) + "\n\n"
            else:
                formatted_text += f"### 分析结果 {i}\n\n"
                formatted_text += str(result) + "\n\n"
        
        return formatted_text
    
    async def get_qa_response(self, question: str) -> QAResponse:
        """获取CSV问答响应"""
        try:
            if not self._csv_module:
                self._initialize_csv_module()
                
            if not self._csv_module:
                raise Exception("CSV问答模块未初始化")
            
            # 切换到sailisi目录执行查询
            original_cwd = os.getcwd()
            sailisi_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 'sailisi')
            os.chdir(sailisi_dir)
            
            try:
                # 调用csv_main函数进行分析
                results = self._csv_module.csv_main(question)
                formatted_response = self._format_csv_response(results)
                
            finally:
                # 恢复原始工作目录
                os.chdir(original_cwd)
            
            return QAResponse(
                question=question,
                answer=formatted_response,
                confidence=0.85
            )
            
        except Exception as e:
            print(f"❌ CSV问答响应生成失败: {str(e)}")
            return QAResponse(
                question=question,
                answer=f"抱歉，CSV数据分析遇到问题：{str(e)}",
                confidence=0.0
            )
    
    async def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        try:
            if not self._csv_module:
                self._initialize_csv_module()
            
            # 检查CSV文件是否存在
            sailisi_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 'sailisi')
            qr_file = os.path.join(sailisi_dir, 'QR台账.csv')
            supplier_file = os.path.join(sailisi_dir, '供应商质量问题台账.csv')
            
            qr_exists = os.path.exists(qr_file)
            supplier_exists = os.path.exists(supplier_file)
            
            status = "healthy" if (self._csv_module and qr_exists and supplier_exists) else "unhealthy"
            
            return {
                "status": status,
                "csv_module_loaded": self._csv_module is not None,
                "qr_file_exists": qr_exists,
                "supplier_file_exists": supplier_exists,
                "message": "CSV问答服务运行正常" if status == "healthy" else "CSV问答服务存在问题"
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "message": "CSV问答服务健康检查失败"
            }










