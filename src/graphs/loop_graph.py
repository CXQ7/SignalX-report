"""
子图定义（用于循环逻辑）
"""
from langgraph.graph import StateGraph, END
from graphs.state import GlobalState


# 创建子图（当前不使用循环，留空供未来扩展）
def create_loop_graph():
    """创建循环节点图"""
    builder = StateGraph(GlobalState)
    
    # 这里可以添加循环节点
    
    return builder.compile()


# 子图实例（如果需要循环逻辑，在这里创建）
subgraph = create_loop_graph()
