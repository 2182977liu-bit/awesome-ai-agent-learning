# 01_min_graph.py —— 不调用任何大模型的最小 LangGraph 图
# 依赖：pip install langgraph==1.3.4（要求 Python 3.11+）
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages


# 1. 定义状态：每个字段都是一个"通道"（channel）
#    messages 用 add_messages 做 reducer（追加消息）；tries 没有 reducer，默认整值覆盖
class State(TypedDict):
    messages: Annotated[list, add_messages]
    tries: int


# 2. 节点就是普通函数：接收当前状态，返回"要更新的字段"（不需要返回全部字段）
def draft(state: State) -> dict:
    tries = state["tries"] + 1
    return {
        "messages": [{"role": "assistant", "content": f"第 {tries} 版草稿"}],
        "tries": tries,
    }


# 3. 条件边的路由函数：只读状态、返回"下一个节点名"，不修改状态
def check(state: State) -> str:
    return "accept" if state["tries"] >= 2 else "retry"


def accept(state: State) -> dict:
    return {"messages": [{"role": "assistant", "content": "通过"}]}


# 4. 建图：节点 + 边（START / END 是两个特殊节点）
builder = StateGraph(State)
builder.add_node("draft", draft)
builder.add_node("accept", accept)
builder.add_edge(START, "draft")
builder.add_conditional_edges("draft", check, {"retry": "draft", "accept": "accept"})
builder.add_edge("accept", END)

# 5. 编译：不传 checkpointer 时就是一张"跑完就忘"的图
graph = builder.compile()

if __name__ == "__main__":
    inputs = {"messages": [{"role": "user", "content": "写一句口号"}], "tries": 0}

    # 6. 用 version="v2" 的流式格式观察每一步：块是 {"type", "ns", "data"} 三段式
    for chunk in graph.stream(inputs, stream_mode="updates", version="v2"):
        for node, update in chunk["data"].items():
            print(f'[{chunk["type"]}] 节点 {node} 返回的字段：{list(update.keys())}')

    # 7. 再跑一次拿最终状态（没传 version，默认是 v1，invoke 直接返回状态字典）
    final = graph.invoke(inputs)
    print("最终消息：", [m.content for m in final["messages"]])
    print("循环次数 tries：", final["tries"])
