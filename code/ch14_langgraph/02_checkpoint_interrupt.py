# 02_checkpoint_interrupt.py —— 持久化 + 人机协作中断
# 依赖：pip install langgraph==1.3.4（要求 Python 3.11+），不需要 API Key
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import Command, interrupt


class State(TypedDict):
    messages: Annotated[list, add_messages]
    log: Annotated[list, lambda old, new: old + new]  # 自定义 reducer：拼接两个列表


def draft(state: State) -> dict:
    return {
        "messages": [{"role": "assistant", "content": "草稿：早睡早起身体好。"}],
        "log": ["draft 执行 1 次"],
    }


def review(state: State) -> dict:
    # ⚠️ interrupt() 之前的所有代码，在图恢复时都会重新执行一遍（官方文档："the node re-runs from the beginning on every resume"）
    #    所以这里不要放"发邮件""扣款"这类不能重复的副作用
    print("  [review] 进入节点（首次执行 + 每次恢复都会打印这一行）")
    decision = interrupt({"question": "是否批准这份草稿？", "draft": state["messages"][-1].content})
    return {
        "messages": [{"role": "assistant", "content": f"审批结果：{decision}"}],
        "log": [f"review 收到：{decision}"],
    }


builder = StateGraph(State)
builder.add_node("draft", draft)
builder.add_node("review", review)
builder.add_edge(START, "draft")
builder.add_edge("draft", "review")
builder.add_edge("review", END)

# 关键：必须编译时带上 checkpointer，否则中断后无法恢复
graph = builder.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    # thread_id 是这份会话状态的"存档位"：同一个 thread_id 会读回同一份状态
    config = {"configurable": {"thread_id": "doc-001"}}

    # 第一次运行：走到 interrupt() 停下
    first = graph.invoke(
        {"messages": [{"role": "user", "content": "帮我写一句健康口号"}], "log": []},
        config,
        version="v2",
    )
    # version="v2" 时 invoke 返回 GraphOutput：.value 是状态，.interrupts 是等待人工回答的负载
    print("停在哪个节点：", graph.get_state(config).next)
    print("等待人工回答：", [item.value for item in first.interrupts])

    # 人工回答后恢复：Command(resume=...) 的值会作为 interrupt() 的返回值送回节点
    second = graph.invoke(Command(resume="同意发布"), config, version="v2")
    print("恢复后 log：", second.value["log"])
    print("恢复后状态是否还在中断：", bool(second.interrupts))
