from time import perf_counter
from uuid import uuid4

from jsonschema import ValidationError, validate

from app.guard.mcp_policy import is_sensitive_mcp_risk
from app.integrations.mcp.client_manager import McpClientManager
from app.integrations.mcp.exceptions import McpIntegrationError
from app.integrations.mcp.models import McpToolDescriptor
from app.integrations.mcp.result_mapper import map_mcp_result
from app.schemas.tool import ToolCost, ToolError, ToolResult
from app.tools.base import BaseTool


class McpToolAdapter(BaseTool):
    """把一个第三方 MCP Tool 适配为项目统一的 ``BaseTool``。

    外部 Server 使用 MCP SDK 的异步协议和 ``CallToolResult``，项目内部 Skill 则只
    依赖同步的 ``run(arguments) -> ToolResult`` 契约。本适配器负责连接两者，并在
    调用前校验 JSON Schema、调用后限制响应大小、统一错误码和补充审计元数据。

    ``is_sensitive`` 根据本地风险配置生成，后续由 ToolGuard 决定是否进入用户授权
    流程。第三方 Server 的 description 只用于展示，不参与安全决策。
    """

    def __init__(self, descriptor: McpToolDescriptor, manager: McpClientManager) -> None:
        """绑定不可变的 Tool 描述和共享 Manager，不在构造阶段连接外部 Server。"""

        self.descriptor = descriptor
        self.manager = manager
        self.name = descriptor.local_name
        self.is_sensitive = is_sensitive_mcp_risk(descriptor.risk_level)

    def run(self, arguments: dict) -> ToolResult:
        """校验参数、调用外部 Tool，并返回项目约定的标准结果。

        所有分支都会生成独立 ``tool_call_id``、记录耗时，并携带来源、Server、风险
        等元数据，便于业务过程日志与操作日志关联。协议或连接问题标记为可重试，
        参数错误和远端明确返回的业务错误不自动重试。
        """

        started_at = perf_counter()

        try:
            # Schema 来自 Tool 发现结果。参数在离开 ai-service 前先做本地校验，
            # 可以减少无效外部调用，也让调用方获得稳定的参数错误码。
            if self.descriptor.input_schema:
                validate(instance=arguments, schema=self.descriptor.input_schema)

            # BaseTool 是同步接口；Manager 内部通过专用事件循环执行 MCP 异步调用。
            raw_result = self.manager.call_tool_sync(self.descriptor, arguments)

            # 映射器负责去除 SDK 类型并执行响应字节上限，防止过大内容进入 Agent 上下文。
            mapped = map_mcp_result(raw_result, self.descriptor.max_response_bytes)
            duration_ms = int((perf_counter() - started_at) * 1000)

            if mapped.is_error:
                # MCP 协议允许正常返回一个 isError=true 的结果，这属于远端 Tool
                # 已执行但业务失败，不应被当成本地连接异常处理。
                return self._failure(
                    code="MCP_TOOL_ERROR",
                    message=mapped.error_message or "MCP tool returned an error",
                    duration_ms=duration_ms,
                    retryable=False,
                    response_truncated=mapped.response_truncated,
                )

            return ToolResult(
                tool_call_id=str(uuid4()),
                tool_name=self.name,
                success=True,
                status="executed",
                data=mapped.data,
                cost=ToolCost(duration_ms=duration_ms),
                metadata=self._metadata(mapped.response_truncated),
            )
        except ValidationError as exc:
            # JSON Schema 不匹配通常需要 Agent 修正参数，重复原请求没有意义。
            return self._failure(
                code="MCP_ARGUMENT_INVALID",
                message=exc.message,
                duration_ms=int((perf_counter() - started_at) * 1000),
                retryable=False,
            )
        except McpIntegrationError as exc:
            # 保留集成层定义的稳定错误码，屏蔽 SDK 的具体异常类型。
            return self._failure(
                code=exc.code,
                message=str(exc),
                duration_ms=int((perf_counter() - started_at) * 1000),
                retryable=True,
            )
        except Exception as exc:
            # 未预见的 SDK/协议错误统一收口，确保外部异常不会直接穿透 Skill 层。
            return self._failure(
                code="MCP_PROTOCOL_ERROR",
                message=str(exc),
                duration_ms=int((perf_counter() - started_at) * 1000),
                retryable=True,
            )

    def _failure(
        self,
        code: str,
        message: str,
        duration_ms: int,
        retryable: bool,
        response_truncated: bool = False,
    ) -> ToolResult:
        """集中构造失败结果，确保各异常分支具有相同字段和审计元数据。"""

        return ToolResult(
            tool_call_id=str(uuid4()),
            tool_name=self.name,
            success=False,
            status="failed",
            error=ToolError(code=code, message=message, retryable=retryable),
            cost=ToolCost(duration_ms=duration_ms),
            metadata=self._metadata(response_truncated),
        )

    def _metadata(self, response_truncated: bool) -> dict:
        """生成不含命令、URL 和 Secret 的调用元数据，供日志与授权模块使用。"""

        return {
            "source": "mcp",
            "server_name": self.descriptor.server_name,
            "external_tool_name": self.descriptor.external_name,
            "risk_level": self.descriptor.risk_level,
            "is_sensitive": self.is_sensitive,
            "response_truncated": response_truncated,
        }
