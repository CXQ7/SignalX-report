"""
主图编排
"""
from langgraph.graph import StateGraph, END
from graphs.state import GlobalState, GraphInput, GraphOutput
from graphs.node import task_execute_node


# 创建状态图，指定工作流的入参和出参
builder = StateGraph(GlobalState, input_schema=GraphInput, output_schema=GraphOutput)

# 添加节点
builder.add_node("task_execute", task_execute_node)

# 设置入口点
builder.set_entry_point("task_execute")

# 添加边到结束节点
builder.add_edge("task_execute", END)

# 编译图
main_graph = builder.compile()
