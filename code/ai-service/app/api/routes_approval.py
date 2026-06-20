from fastapi import APIRouter

from app.guard.approval_service import ApprovalService
from app.schemas.common import StandardResponse

router = APIRouter()


@router.post("/{approval_id}/confirm", response_model=StandardResponse)
async def confirm_approval(approval_id: str) -> StandardResponse:
    # 用户确认敏感操作后，后端应回调该接口。
    # 当前骨架只更新占位状态；后续需要恢复 execution_state 中挂起的 Agent/Tool。
    ApprovalService().approve(approval_id)
    return StandardResponse(success=True, code="OK", message="approved", data={"approval_id": approval_id})


@router.post("/{approval_id}/cancel", response_model=StandardResponse)
async def cancel_approval(approval_id: str) -> StandardResponse:
    # 用户取消敏感操作后，后端应回调该接口。
    # 后续这里需要把 sensitive_approvals 标记为 rejected/cancelled，并终止挂起执行。
    ApprovalService().reject(approval_id, reason="user_cancelled")
    return StandardResponse(success=True, code="OK", message="cancelled", data={"approval_id": approval_id})
