# tracing_min.py —— 给第4章的 Agent 加最小埋点
# pip install opentelemetry-api opentelemetry-sdk
import time
from contextlib import contextmanager

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

# 教学用控制台导出；生产换成 OTLP exporter 指向你的后端
trace.set_tracer_provider(TracerProvider())
trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(ConsoleSpanExporter())
)
tracer = trace.get_tracer("my-agent")


@contextmanager
def tool_span(tool_name: str, args: dict):
    """
    给每次工具调用开一个 span。
    注意：只记录你自己命名空间的业务属性，gen_ai.* 留给语义约定。
    """
    with tracer.start_as_current_span(f"execute_tool {tool_name}") as span:
        span.set_attribute("agent.tool.name", tool_name)
        span.set_attribute("agent.tool.arg_keys", ",".join(sorted(args)))
        start = time.perf_counter()
        try:
            yield span
            span.set_attribute("agent.tool.ok", True)
        except Exception as exc:
            span.set_attribute("agent.tool.ok", False)
            span.set_attribute("agent.tool.error", type(exc).__name__)
            raise
        finally:
            # 耗时统一用毫秒，别混用秒和毫秒
            span.set_attribute("agent.tool.duration_ms", (time.perf_counter() - start) * 1000)
