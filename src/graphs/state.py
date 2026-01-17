"""
全局状态定义
"""
from typing import Optional, List
from pydantic import BaseModel, Field


class GlobalState(BaseModel):
    """全局状态定义"""
    task_type: str = Field(default="", description="任务类型")
    params: dict = Field(default={}, description="任务参数")
    result: Optional[dict] = Field(default=None, description="任务结果")
    error_message: Optional[str] = Field(default=None, description="错误信息")
    task_id: str = Field(default="", description="任务ID")


class GraphInput(BaseModel):
    """工作流输入"""
    task_type: str = Field(default="", description="任务类型")
    params: dict = Field(default={}, description="任务参数")


class GraphOutput(BaseModel):
    """工作流输出"""
    result: dict = Field(..., description="执行结果")


# 节点输入输出定义
class TaskExecuteInput(BaseModel):
    """任务执行节点输入"""
    task_id: str = Field(default="", description="任务ID")
    task_type: str = Field(default="", description="任务类型")
    params: dict = Field(default={}, description="任务参数")


class TaskExecuteOutput(BaseModel):
    """任务执行节点输出"""
    result: dict = Field(default={}, description="任务结果")
    error_message: Optional[str] = Field(default=None, description="错误信息")
