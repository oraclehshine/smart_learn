import asyncio
from concurrent.futures import TimeoutError as FutureTimeoutError
from threading import Event, Thread
from typing import Coroutine, TypeVar

from app.integrations.mcp.exceptions import McpCallTimeoutError

T = TypeVar("T")


class AsyncRuntime:
    """为同步 Tool 链提供长期运行的异步事件循环。

    MCP Python SDK 的客户端方法都是异步方法，而当前项目的 Tool、Skill 和 Agent
    仍然通过同步 ``run()/execute()`` 调用。这里使用一个独立守护线程持续运行事件
    循环，再通过 ``run_coroutine_threadsafe`` 提交 MCP 协程，避免在 FastAPI 已经
    运行的事件循环中错误调用 ``asyncio.run()``。

    这是兼容现有同步架构的过渡层。将来主调用链全部改为 async 后，可以让
    McpToolAdapter 直接 await MCP Client，并删除本类。
    """

    def __init__(self) -> None:
        # 每个 Runtime 独占一个事件循环，不能复用 FastAPI 所在线程的事件循环。
        self._loop = asyncio.new_event_loop()

        # 主线程需要等后台线程完成 asyncio.set_event_loop 后才能提交任务；
        # Event 用于避免线程刚启动时出现竞态条件。
        self._ready = Event()

        # daemon=True 保证解释器异常退出时不会被该线程永久阻塞。
        # 正常关闭仍应调用 close()，让服务生命周期可控。
        self._thread = Thread(target=self._run_loop, name="mcp-async-runtime", daemon=True)
        self._thread.start()
        self._ready.wait(timeout=5)

    def _run_loop(self) -> None:
        """在线程内部绑定并永久运行事件循环，直到 close() 请求停止。"""

        asyncio.set_event_loop(self._loop)
        self._ready.set()
        self._loop.run_forever()

    def run(self, coroutine: Coroutine[object, object, T], timeout_seconds: int) -> T:
        """把异步 MCP 调用提交到后台循环，并同步等待返回值。

        参数：
        - coroutine：已经创建的协程对象，例如 ``manager.call_tool(...)``；
        - timeout_seconds：同步调用方最多等待的秒数。

        超时后会先取消 Future，再抛出项目定义的 ``McpCallTimeoutError``。这样
        McpToolAdapter 可以把超时转换成统一 ToolError，而不是把 concurrent.futures
        的底层异常暴露给 Agent。
        """

        if not self._thread.is_alive():
            # 协程对象如果不关闭，会在垃圾回收时产生“coroutine was never awaited”警告。
            coroutine.close()
            raise RuntimeError("MCP async runtime is not available")

        future = asyncio.run_coroutine_threadsafe(coroutine, self._loop)
        try:
            return future.result(timeout=timeout_seconds)
        except FutureTimeoutError as exc:
            future.cancel()
            raise McpCallTimeoutError(f"MCP call timed out after {timeout_seconds} seconds") from exc

    def close(self) -> None:
        """停止后台循环并等待线程退出。

        本方法由 FastAPI lifespan 的关闭阶段调用。它不会强制结束当前 Python
        进程，也不会删除配置；只负责释放本 Runtime 创建的线程和事件循环执行权。
        """

        if self._loop.is_running():
            self._loop.call_soon_threadsafe(self._loop.stop)
        if self._thread.is_alive():
            self._thread.join(timeout=2)
