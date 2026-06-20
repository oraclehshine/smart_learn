from uuid import uuid4

from app.agents.registry import get_agent
from app.config import get_settings
from app.db.repositories.agent_repo import AgentRepository
from app.db.repositories.intent_repo import IntentRepository
from app.db.repositories.query_repo import QueryRepository
from app.intent.prompt_extractor import PromptExtractor
from app.intent.router import IntentRouter
from app.intent.small_model_client import SmallModelIntentClient
from app.logging.operation_logger import OperationLogger
from app.logging.process_logger import ProcessLogger
from app.schemas.query import AnswerResponse, QueryRequest


class QueryService:
    """用户请求主编排服务。

    主链路：
    API/MCP 接入 -> Query 落库 -> 提示词抽取 -> 小模型意图识别
    -> Agent 路由 -> Skill/Tool 执行 -> Answer 落库 -> 日志记录。
    """

    def __init__(self) -> None:
        self.query_repo = QueryRepository()
        self.intent_repo = IntentRepository()
        self.agent_repo = AgentRepository()
        self.process_logger = ProcessLogger()
        self.operation_logger = OperationLogger()

    def handle_query(self, req: QueryRequest) -> AnswerResponse:
        request_id = f"req_{uuid4().hex}"

        # 1. 保存用户原始问题。
        query_id = self.query_repo.create_query(
            {
                "request_id": request_id,
                "user_id": req.user_id,
                "session_id": req.session_id,
                "query_text": req.query_text,
                "stream": req.stream,
                "context_json": req.context,
            }
        )
        self.operation_logger.log(
            {
                "request_id": request_id,
                "operator_type": "api",
                "operator_id": "routes_chat",
                "event_type": "query_created",
                "level": "info",
                "message": "Query created.",
                "detail_json": {"query_id": query_id},
            }
        )

        # 2. 意图识别前先抽取核心提示词。
        extraction = PromptExtractor().extract(req.query_text, req.context)
        extraction_id = self.intent_repo.create_prompt_extraction(
            {
                "request_id": request_id,
                "query_id": query_id,
                "raw_prompt": extraction.raw_prompt,
                "extracted_prompt": extraction.extracted_prompt,
                "keywords": extraction.keywords,
                "related_asset_ids": extraction.related_asset_ids,
            }
        )
        self.process_logger.log(
            {
                "request_id": request_id,
                "stage": "prompt_extraction",
                "module_name": "PromptExtractor",
                "input_json": {"raw_prompt": req.query_text},
                "output_json": extraction.model_dump(),
                "status": "completed",
            }
        )

        # 3. 调用小模型识别意图，并路由到目标 Agent。
        intent = SmallModelIntentClient().recognize(extraction.extracted_prompt)
        agent_name = IntentRouter().resolve_agent_name(intent)
        self.intent_repo.create_intent_log(
            {
                "request_id": request_id,
                "query_id": query_id,
                "extraction_id": extraction_id,
                "model_name": get_settings().intent_model_name,
                "intent_type": intent.intent_type,
                "confidence": intent.confidence,
                "route_advice_json": intent.route_advice.model_dump(),
                "reason": intent.reason,
                "input_json": {"extracted_prompt": extraction.extracted_prompt},
                "output_json": intent.model_dump(),
            }
        )
        self.process_logger.log(
            {
                "request_id": request_id,
                "stage": "intent_recognition",
                "module_name": get_settings().intent_model_name,
                "input_json": {"extracted_prompt": extraction.extracted_prompt},
                "output_json": intent.model_dump(),
                "status": "completed",
            }
        )

        # 4. 创建 Agent 执行记录。
        agent = get_agent(agent_name)
        context = {
            "request_id": request_id,
            "query_id": query_id,
            "user_id": req.user_id,
            "query_text": req.query_text,
            "intent": intent.model_dump(),
            "context": req.context,
        }
        agent_run_id = self.agent_repo.create_agent_run(
            {
                "request_id": request_id,
                "query_id": query_id,
                "user_id": req.user_id,
                "intent_type": intent.intent_type,
                "target_agent": agent_name,
                "input_json": context,
            }
        )

        # 将 agent_run_id 放回上下文，方便 Skill/Tool 写日志时关联 agent_runs。
        context["agent_run_id"] = agent_run_id
        self.operation_logger.log(
            {
                "request_id": request_id,
                "agent_run_id": agent_run_id,
                "operator_type": "agent",
                "operator_id": agent_name,
                "event_type": "agent_started",
                "level": "info",
                "message": "Agent execution started.",
                "detail_json": {"intent_type": intent.intent_type},
            }
        )

        # 5. 执行 Agent。Agent 内部调度 Skill，Skill 通过 ToolGuard 调用 Tool。
        try:
            result = agent.run(context)
            self.agent_repo.complete_agent_run(agent_run_id, result)
        except Exception as exc:
            self.agent_repo.fail_agent_run(agent_run_id, str(exc))
            self.operation_logger.log(
                {
                    "request_id": request_id,
                    "agent_run_id": agent_run_id,
                    "operator_type": "agent",
                    "operator_id": agent_name,
                    "event_type": "agent_failed",
                    "level": "error",
                    "message": str(exc),
                }
            )
            raise

        # 6. 保存最终回答。
        answer_id = self.query_repo.create_answer({"request_id": request_id, "query_id": query_id, "result_json": result})
        self.process_logger.log(
            {
                "request_id": request_id,
                "agent_run_id": agent_run_id,
                "stage": "query_flow",
                "module_name": "QueryService",
                "input_json": req.model_dump(),
                "output_json": {"answer_id": answer_id, "result": result},
                "status": "completed",
            }
        )
        self.operation_logger.log(
            {
                "request_id": request_id,
                "agent_run_id": agent_run_id,
                "operator_type": "service",
                "operator_id": "QueryService",
                "event_type": "query_completed",
                "level": "info",
                "message": "Query completed.",
                "detail_json": {"answer_id": answer_id},
            }
        )

        return AnswerResponse(
            request_id=request_id,
            answer_id=answer_id,
            success=True,
            code="OK",
            message="success",
            data=result,
        )
