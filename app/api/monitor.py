# import asyncio
# import builtins
# import datetime
# from typing import Optional, Any
#
# from starlette.websockets import WebSocket
#
# from app.api.context import get_thread_context
#
#
# def _emit(
#         self,
#         event_type: str,
#         message: str,
#         data: Optional[dict[str,Any]] = None,
# )->None:
#     """
#     构造统一监控事件，并尝试推送到当前thread_id对应的前端连接
#
#     :param event_type: 事件类型，如 tool_start、assistant_call
#     :param message: 面向前端展示的事件说明
#     :param data: 附加结构化数据
#     """
#
#     payload = {
#         "type": "monitor_event",
#         "event": event_type,
#         "message": message,
#         "data": data or {},
#         "timestamp": datetime.datetime.now().isoformat(),
#     }
#
#     if self.websocket_manager:
#         try:
#             # thread_id 来自ContextVar，确保事件只推给当前任务对应的前端链接
#             thread_id = get_thread_context()
#             manager_loop = self.websocket_manager.loop
#
#             if manager_loop and thread_id:
#                 self._send_to_websocket(payload,thread_id,manager_loop)
#
#         except Exception as e:
#             print(f"[Monitor] WebSocket send failed: {e}")
#
#     # DeepAgents 脚本调试时，如果运行时暴露了 stream_writer，也同步写入流式输出
#     if hasattr(builtins,"runtime") and hasattr(builtins,"stream_writer"):
#         try:
#             builtins.runtime.stream_writer(payload)
#         except Exception as e:
#             pass
#
#     # 控制台保底输出，便于无前端场景下观察执行过程
#     print(f"\n[Monitor:{event_type}] {message}]")
#
#
#
# def _send_to_websocket(
#         self,
#         payload: dict[str,Any],
#         thread_id: str,
#         manager_loop: asyncio.AbstractEventLoop
# ) -> None:
#     """
#     将监控事件推送到指定的前端连接
#
#     :param payload: 监控事件数据
#     :param thread_id: 前端连接对应的线程ID
#     :param manager_loop: WebSocketManager的事件循环
#     """
#     try:
#         current_loop = asyncio.get_running_loop()
#     except RuntimeError:
#         current_loop = None
#
#     coroutine = self.websocket_manager.send_to_thread(payload,thread_id )
#     if current_loop and current_loop == manager_loop:
#         # 已经在 WebSocket 所属事件循环中，直接创建异步任务即可
#         current_loop.create_task(coroutine)
#     else:
#         # 不在同一个事件循环中时，线程安全地投递到 manager_loop
#         asyncio.run_coroutine_threadsafe(coroutine,manager_loop)
#
#
# class ConnectionManager:
#     """
#     WebSocket 连接管理器，用于管理前端连接和推送监控事件
#
#     active_connections 使用 thread_id 作为 key，确保监控时间只推送给当前任务对应的前端连接，避免多任务并发时串台
#     """
#
#     def __init__(self) -> None:
#         self.active_connections: dict[str,WebSocket] = {}
#
#         self.loop: Optional[asyncio.AbstractEventLoop] = None
#
#     def set_loop(self, loop: asyncio.AbstractEventLoop) -> None:
#         """
#         记录 FastAPI/WebSocket 所在的事件循环，供后台线程安全投递消息
#
#         :param loop: 事件循环对象
#         """
#         self.loop = loop
#
#     async def connect(self, websocket: WebSocket, thread_id: str) -> None:
#         """接受 WebSocket 连接，并按 thread_id 保存"""
#         await websocket.accept()
#         self.active_connections[thread_id] = websocket
#
#     async def send_to_thread(self, message: dict[str, Any], thread_id: str) -> None:
#         """向指定 thread_id 对应的前端连接发送 JSON 消息"""
#         if thread_id in self.active_connections:
#             websocket = self.active_connections[thread_id]
#             await websocket.send_json(message)

# import asyncio
# import builtins
# import datetime
# from typing import Optional, Any
#
# from starlette.websockets import WebSocket
#
# from app.api.context import get_thread_context


# class ConnectionManager:
#     """
#     WebSocket 连接管理器，用于管理前端连接和推送监控事件
#     """
#     def __init__(self) -> None:
#         self.active_connections: dict[str, WebSocket] = {}
#         self.loop: Optional[asyncio.AbstractEventLoop] = None
#
#     def set_loop(self, loop: asyncio.AbstractEventLoop) -> None:
#         self.loop = loop
#
#     async def connect(self, websocket: WebSocket, thread_id: str) -> None:
#         await websocket.accept()
#         self.active_connections[thread_id] = websocket
#
#     def disconnect(self, websocket: WebSocket, thread_id: str):
#         # 这里看你的数据结构是怎么存的，如果是字典：
#         if thread_id in self.active_connections:
#             del self.active_connections[thread_id]
#
#     async def send_to_thread(self, message: dict[str, Any], thread_id: str) -> None:
#         if thread_id in self.active_connections:
#             websocket = self.active_connections[thread_id]
#             await websocket.send_json(message)
#
#
# class Monitor:
#     """
#     监控类：负责将 Agent 运行过程中的事件推送到前端
#     """
#     def __init__(self, websocket_manager: Optional[ConnectionManager] = None):
#         self.websocket_manager = websocket_manager
#
#     def _emit(
#         self,
#         event_type: str,
#         message: str,
#         data: Optional[dict[str, Any]] = None,
#     ) -> None:
#         """底层核心推送逻辑（你之前提供的代码）"""
#         payload = {
#             "type": "monitor_event",
#             "event": event_type,
#             "message": message,
#             "data": data or {},
#             "timestamp": datetime.datetime.now().isoformat(),
#         }
#
#         if self.websocket_manager:
#             try:
#                 thread_id = get_thread_context()
#                 manager_loop = self.websocket_manager.loop
#                 if manager_loop and thread_id:
#                     self._send_to_websocket(payload, thread_id, manager_loop)
#             except Exception as e:
#                 print(f"[Monitor] WebSocket send failed: {e}")
#
#         if hasattr(builtins, "runtime") and hasattr(builtins, "stream_writer"):
#             try:
#                 builtins.runtime.stream_writer(payload)
#             except Exception:
#                 pass
#
#         print(f"\n[Monitor:{event_type}] {message}")
#
#     def _send_to_websocket(
#         self,
#         payload: dict[str, Any],
#         thread_id: str,
#         manager_loop: asyncio.AbstractEventLoop,
#     ) -> None:
#         """跨事件循环安全投递（你之前提供的代码）"""
#         try:
#             current_loop = asyncio.get_running_loop()
#         except RuntimeError:
#             current_loop = None
#
#         coroutine = self.websocket_manager.send_to_thread(payload, thread_id)
#         if current_loop and current_loop == manager_loop:
#             current_loop.create_task(coroutine)
#         else:
#             asyncio.run_coroutine_threadsafe(coroutine, manager_loop)
#
#     # ==========================================
#     # 以下就是文档中提到但缺失的四个业务方法
#     # ==========================================
#
#     def report_tool(self, tool_name: str, status: str = "start", data: dict = None) -> None:
#         """报告工具执行状态"""
#         msg = f"正在执行工具: {tool_name} ({status})"
#         self._emit("tool_event", msg, data)
#
#     def report_assistant(self, assistant_name: str, data: dict = None) -> None:
#         """报告子智能体调用状态"""
#         msg = f"正在调用助手: {assistant_name}"
#         self._emit("assistant_event", msg, data)
#
#     def report_task_result(self, result: str) -> None:
#         """报告任务最终结果"""
#         self._emit("task_result", "任务执行完成", {"result": result})
#
#     def report_session_dir(self, session_dir: str) -> None:
#         """报告当前会话输出目录"""
#         msg = f"会话输出目录: {session_dir}"
#         self._emit("session_dir", msg, {"session_dir": session_dir})
#
# # 实例化并暴露给外部
# manager = ConnectionManager()
# monitor = Monitor(websocket_manager=manager)


import asyncio
import builtins
import datetime
from typing import Optional, Any

from starlette.websockets import WebSocket

from app.api.context import get_thread_context


class ConnectionManager:
    """
    WebSocket 连接管理器，用于管理前端连接和推送监控事件
    """

    def __init__(self) -> None:
        self.active_connections: dict[str, WebSocket] = {}
        self.loop: Optional[asyncio.AbstractEventLoop] = None

    def set_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        self.loop = loop

    async def connect(self, websocket: WebSocket, thread_id: str) -> None:
        await websocket.accept()
        self.active_connections[thread_id] = websocket

    async def send_to_thread(self, message: dict[str, Any], thread_id: str) -> None:
        if thread_id in self.active_connections:
            websocket = self.active_connections[thread_id]
            await websocket.send_json(message)

    def disconnect(self, websocket: WebSocket, thread_id: str) -> None:
        # 断开连接时，确保只删除当前断开的那个 websocket 对象，防止把新建立的连接误删
        if self.active_connections.get(thread_id) is websocket:
            del self.active_connections[thread_id]


class Monitor:
    """
    监控类：负责将 Agent 运行过程中的事件推送到前端
    """

    def __init__(self, websocket_manager: Optional[ConnectionManager] = None):
        self.websocket_manager = websocket_manager

    def _emit(
            self,
            event_type: str,
            message: str,
            data: Optional[dict[str, Any]] = None,
    ) -> None:
        """底层核心推送逻辑"""
        payload = {
            "type": "monitor_event",
            "event": event_type,
            "message": message,
            "data": data or {},
            "timestamp": datetime.datetime.now().isoformat(),
        }

        if self.websocket_manager:
            try:
                thread_id = get_thread_context()
                manager_loop = self.websocket_manager.loop
                if manager_loop and thread_id:
                    self._send_to_websocket(payload, thread_id, manager_loop)
            except Exception as e:
                print(f"[Monitor] WebSocket send failed: {e}")

        if hasattr(builtins, "runtime") and hasattr(builtins.runtime, "stream_writer"):
            try:
                builtins.runtime.stream_writer(payload)
            except Exception:
                pass

        print(f"\n[Monitor:{event_type}] {message}")

    def _send_to_websocket(
            self,
            payload: dict[str, Any],
            thread_id: str,
            manager_loop: asyncio.AbstractEventLoop,
    ) -> None:
        """跨事件循环安全投递"""
        try:
            current_loop = asyncio.get_running_loop()
        except RuntimeError:
            current_loop = None

        coroutine = self.websocket_manager.send_to_thread(payload, thread_id)
        if current_loop and current_loop == manager_loop:
            current_loop.create_task(coroutine)
        else:
            asyncio.run_coroutine_threadsafe(coroutine, manager_loop)

    # ==========================================
    # 核心修正：与教程代码的调用参数严格对齐
    # ==========================================

    def report_tool(self, tool_name: str, args: dict = None) -> None:
        """报告工具执行状态（匹配工具内部调用的 args 关键字）"""
        msg = f"正在执行工具: {tool_name}"
        # 将 args 作为 data 发送给前端
        self._emit("tool_start", msg, args)

    def report_assistant(self, assistant_name: str, args: dict = None) -> None:
        """报告子智能体调用状态"""
        msg = f"正在调用助手: {assistant_name}"
        self._emit("assistant_call", msg, args)

    def report_task_result(self, result: str) -> None:
        """报告任务最终结果"""
        self._emit("task_result", "任务执行完成", {"result": result})

    def report_session_dir(self, session_dir: str) -> None:
        """报告当前会话输出目录"""
        msg = f"会话输出目录: {session_dir}"
        self._emit("session_created", msg, {"path": session_dir})

    def report_task_cancelled(self) -> None:
        """报告任务被取消"""
        self._emit("task_cancelled", "任务已取消", {})


# ==========================================
# 必须在这里实例化，否则工具代码 import 会报错
# ==========================================
manager = ConnectionManager()
monitor = Monitor(websocket_manager=manager)