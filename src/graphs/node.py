"""
节点函数定义
"""
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from langchain_core.messages import HumanMessage, SystemMessage
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from graphs.state import TaskExecuteInput, TaskExecuteOutput


def task_execute_node(
    state: TaskExecuteInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> TaskExecuteOutput:
    """
    title: 任务执行节点
    desc: 执行异步任务处理，根据任务类型调用大语言模型生成内容
    integrations: 大语言模型, 对象存储
    """
    ctx = runtime.context

    # 从state中获取参数
    import uuid
    task_id = state.task_id if state.task_id else str(uuid.uuid4())
    task_type = state.task_type
    params = state.params

    # 根据任务类型执行不同的处理逻辑
    try:
        result = {
            "task_id": task_id,
            "task_type": task_type,
            "status": "processing"
        }

        # 文本生成任务 - 调用大语言模型
        if task_type in ["news_summary", "media_analysis", "keyword_summary", 
                          "keyword_analysis", "comprehensive_analysis", "report_summary"]:
            
            # 构建prompt
            system_prompt = "你是舆情分析系统的专业助手。"
            user_prompt = f"请处理以下任务: {task_type}，参数: {json.dumps(params, ensure_ascii=False)}"
            
            # 调用大语言模型
            llm_client = LLMClient(ctx=ctx)
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = llm_client.invoke(
                messages=messages,
                temperature=0.7,
                max_completion_tokens=1000
            )
            
            # 安全处理响应内容
            if isinstance(response.content, str):
                generated_text = response.content
            else:
                generated_text = str(response.content)
            
            result.update({
                "text_type": task_type,
                "generated_text": generated_text,
                "success": True
            })
            
        # 图片生成任务
        elif task_type in ["trend_chart", "source_pie", "word_cloud", "comprehensive_chart"]:
            # 对于图片生成任务，这里生成处理指令
            system_prompt = "你是舆情分析系统的图表生成助手。"
            user_prompt = f"请生成以下图表: {task_type}，参数: {json.dumps(params, ensure_ascii=False)}"
            
            llm_client = LLMClient(ctx=ctx)
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = llm_client.invoke(
                messages=messages,
                temperature=0.3,
                max_completion_tokens=500
            )
            
            result.update({
                "chart_type": task_type,
                "processing_instruction": str(response.content),
                "success": True
            })
        else:
            # 未知任务类型
            result.update({
                "success": False,
                "error": f"Unknown task type: {task_type}"
            })

        return TaskExecuteOutput(result=result)
    except Exception as e:
        return TaskExecuteOutput(
            result={"success": False, "error": str(e)},
            error_message=str(e)
        )
