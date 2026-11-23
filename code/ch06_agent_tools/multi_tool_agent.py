# multi_tool_agent.py
"""
多功能 Agent —— 整合多种工具
作者：青松与桑叶
"""
import os
import json
import sqlite3
import subprocess
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
)

# ==================== 工具实现 ====================

def get_weather(city: str) -> str:
    """获取天气（模拟数据）"""
    data = {
        "北京": {"temperature": 35, "weather": "晴天", "humidity": 40},
        "上海": {"temperature": 28, "weather": "多云", "humidity": 65},
        "广州": {"temperature": 32, "weather": "阵雨", "humidity": 80},
        "深圳": {"temperature": 30, "weather": "阴天", "humidity": 75},
    }
    result = data.get(city, {"temperature": 25, "weather": "未知", "humidity": 50})
    return json.dumps(result, ensure_ascii=False)


def calculate(expression: str) -> str:
    """安全计算数学表达式"""
    try:
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expression):
            return json.dumps({"error": "不允许的字符"})
        return json.dumps({"result": eval(expression)})
    except Exception as e:
        return json.dumps({"error": str(e)})


def execute_python(code: str) -> str:
    """执行 Python 代码"""
    try:
        result = subprocess.run(
            ["python3", "-c", code],
            capture_output=True, text=True, timeout=30,
        )
        if result.stderr:
            return f"错误：\n{result.stderr}"
        return result.stdout if result.stdout else "执行成功，无输出。"
    except subprocess.TimeoutExpired:
        return "执行超时（30秒）"
    except Exception as e:
        return f"异常：{e}"


def web_search(query: str) -> str:
    """模拟网络搜索"""
    mock = {
        "Python": [
            {"title": "Python 官方文档", "snippet": "Python 是一种高级编程语言。"},
            {"title": "Python 入门教程", "snippet": "从零开始学习 Python 编程。"},
        ],
    }
    for keyword, items in mock.items():
        if keyword.lower() in query.lower():
            return json.dumps(items, ensure_ascii=False)
    return json.dumps([{
        "title": f"'{query}' 的搜索结果",
        "snippet": f"这是关于 '{query}' 的模拟结果。",
    }], ensure_ascii=False)


def read_file(filepath: str) -> str:
    """读取文件"""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        return content[:5000] if len(content) > 5000 else content
    except FileNotFoundError:
        return f"文件 '{filepath}' 不存在"
    except Exception as e:
        return f"读取错误：{e}"


def write_file(filepath: str, content: str) -> str:
    """写入文件"""
    try:
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"已写入 {filepath}（{len(content)} 字符）"
    except Exception as e:
        return f"写入错误：{e}"


def list_files(directory: str = ".") -> str:
    """列出目录文件"""
    try:
        files = os.listdir(directory)
        if not files:
            return f"'{directory}' 为空"
        return "\n".join(
            f"[{'目录' if os.path.isdir(os.path.join(directory, f)) else '文件'}] {f}"
            for f in sorted(files)[:30]
        )
    except Exception as e:
        return f"错误：{e}"


# 初始化演示数据库
db_conn = sqlite3.connect(":memory:")
db_conn.execute("""
    CREATE TABLE products (
        id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL, stock INTEGER
    )
""")
db_conn.executemany(
    "INSERT INTO products VALUES (?,?,?,?,?)",
    [(1, "Python 入门", "书籍", 59.9, 100),
     (2, "机械键盘", "电子", 299.0, 50),
     (3, "蓝牙耳机", "电子", 199.0, 80),
     (4, "AI Agent 实战", "书籍", 79.9, 30)],
)
db_conn.commit()


def query_database(sql: str) -> str:
    """查询数据库（仅 SELECT）"""
    try:
        if not sql.strip().upper().startswith("SELECT"):
            return "错误：仅支持 SELECT 查询"
        cursor = db_conn.execute(sql)
        cols = [d[0] for d in cursor.description]
        rows = [dict(zip(cols, r)) for r in cursor.fetchall()]
        return json.dumps(rows, ensure_ascii=False) if rows else "查询为空"
    except Exception as e:
        return f"查询错误：{e}"


# 工具映射
TOOL_MAP = {
    "get_weather": get_weather,
    "calculate": calculate,
    "execute_python": execute_python,
    "web_search": web_search,
    "read_file": read_file,
    "write_file": write_file,
    "list_files": list_files,
    "query_database": query_database,
}

# ==================== 工具定义 ====================
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的天气信息（温度、天气状况、湿度）",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名称，如：北京、上海"},
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "计算数学表达式，支持加减乘除和括号",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "数学表达式"},
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "execute_python",
            "description": "执行 Python 代码。适用于复杂数学计算、数据处理等场景。代码应用 print() 输出结果。",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {"type": "string", "description": "Python 代码"},
                },
                "required": ["code"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "搜索互联网信息。当需要查找实时数据、最新资讯或不确定的知识时使用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "搜索关键词"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取文件内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "文件路径"},
                },
                "required": ["filepath"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "将内容写入文件（覆盖模式）",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "文件路径"},
                    "content": {"type": "string", "description": "要写入的内容"},
                },
                "required": ["filepath", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "列出目录中的文件和子目录",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string", "description": "目录路径，默认当前目录"},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_database",
            "description": (
                "查询产品数据库。products 表字段：id, name(名称), category(类别), price(价格), stock(库存)。"
                "仅支持 SELECT。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "sql": {"type": "string", "description": "SQL SELECT 语句"},
                },
                "required": ["sql"],
            },
        },
    },
]

# ==================== Agent 核心 ====================
SYSTEM_PROMPT = (
    "你是一个多功能智能助手，拥有以下能力：\n"
    "- 查询天气\n"
    "- 数学计算\n"
    "- 执行 Python 代码\n"
    "- 搜索互联网\n"
    "- 读写文件\n"
    "- 查询数据库\n\n"
    "请根据用户的问题，选择合适的工具来完成任务。\n"
    "如果需要多步操作，请一步步来。\n"
    "获取到足够信息后，用自然语言给出最终回答。"
)


def run_agent(user_message: str, max_rounds: int = 8) -> str:
    """运行多功能 Agent"""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    print(f"{'='*60}")
    print(f"用户：{user_message}")
    print(f"{'='*60}\n")

    for i in range(max_rounds):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            print(f"Agent：{msg.content}\n")
            return msg.content

        messages.append(msg)

        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments)
            print(f"  [工具] {name}({json.dumps(args, ensure_ascii=False)})")

            result = TOOL_MAP[name](**args)
            # 截断过长的结果
            if len(result) > 2000:
                result = result[:2000] + "\n...（结果已截断）"
            print(f"  [结果] {result}\n")

            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result,
            })

    return "达到最大循环次数。"


# ==================== 交互入口 ====================
if __name__ == "__main__":
    print("多功能 Agent 已启动！输入 'quit' 退出\n")

    while True:
        user_input = input("你：").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("再见！")
            break
        if not user_input:
            continue
        run_agent(user_input)
