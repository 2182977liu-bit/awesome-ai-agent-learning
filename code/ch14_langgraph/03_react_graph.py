# 03_react_graph.py —— 用 StateGraph 手搭一个会调用工具的 ReAct 循环
# 依赖：pip install langgraph==1.3.4 langchain-openai
# 需要环境变量：API_KEY / BASE_URL / MODEL（配置约定见 code/README.md）
import os
from typing import Annotated, TypedDict

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition


class State(TypedDict):
    messages: Annotated[list, add_messages]


@tool
def get_weather(city: str) -> str:
    """查询指定城市今天的天气（教学用固定数据，不联网）。"""
    return f"{city}：晴，22°C，东南风 2 级"


tools = [get_weather]

# 全项目统一的三个环境变量；ChatOpenAI 只是模型客户端，不用无参的 OpenAI 构造
model = ChatOpenAI(
    api_key=os.environ.get("API_KEY", "your-api-key"),
    base_url=os.environ.get("BASE_URL", "https://api.openai.com/v1"),
    model=os.environ.get("MODEL", "gpt-6.2-sol"),
    temperature=0,
).bind_tools(tools)


def call_model(state: State) -> dict:
    # 模型只负责"看消息、决定说还是调工具"，真正的循环由图的边来完成
    return {"messages": [model.invoke(state["messages"])]}


builder = StateGraph(State)
builder.add_node("agent", call_model)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "agent")
# tools_condition：最后一条消息带 tool_calls 时路由到 "tools"，否则路由到 "__end__"
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")  # 工具跑完回到模型，形成 ReAct 循环

# 带 checkpointer：同一个 thread_id 的多轮对话会自动带上历史消息
graph = builder.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "weather-1"}}
    user_input = {"messages": [{"role": "user", "content": "上海今天天气怎么样？"}]}

    for chunk in graph.stream(user_input, config, stream_mode="updates", version="v2"):
        for node, update in chunk["data"].items():
            last = update["messages"][-1]
            tool_calls = getattr(last, "tool_calls", None)
            if tool_calls:
                print(f"节点 {node}：请求调用工具 {[c['name'] for c in tool_calls]}")
            else:
                print(f"节点 {node}：{last.content}")

    print("历史消息条数：", len(graph.get_state(config).values["messages"]))
