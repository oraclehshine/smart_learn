import requests

from app.config import get_settings


class LlmService:
    """OpenAI-compatible LLM 调用服务。

    当前项目的 AI 模型计划使用 OpenCode Go 计划中的 deepseeek-ve-pro。
    为了避免把平台调用细节散落到各个 Tool 中，这里统一封装模型调用能力。

    环境变量约定：
    - AI_SERVICE_LLM_API_KEY：模型平台密钥；
    - AI_SERVICE_LLM_MODEL：模型名，默认 deepseeek-ve-pro；
    - AI_SERVICE_LLM_BASE_URL：OpenAI-compatible API Base URL。
    """

    def is_configured(self) -> bool:
        """判断模型调用所需配置是否完整。"""

        settings = get_settings()
        return bool(settings.llm_api_key and settings.llm_base_url)

    def chat(self, messages: list[dict], temperature: float = 0.3) -> dict:
        """调用 Chat Completions 接口并返回原始 JSON。

        如果平台 Base URL 是 https://example.com/v1，则实际请求地址为：
        https://example.com/v1/chat/completions
        """

        settings = get_settings()
        if not settings.llm_api_key:
            raise RuntimeError("AI_SERVICE_LLM_API_KEY is not configured")
        if not settings.llm_base_url:
            raise RuntimeError("AI_SERVICE_LLM_BASE_URL is not configured")

        url = settings.llm_base_url.rstrip("/") + "/chat/completions"
        payload = {
            "model": settings.llm_model,
            "messages": messages,
            "temperature": temperature,
        }
        headers = {
            "Authorization": f"Bearer {settings.llm_api_key}",
            "Content-Type": "application/json",
        }

        response = requests.post(url, json=payload, headers=headers, timeout=settings.llm_timeout_seconds)
        response.raise_for_status()
        return response.json()

    def generate_text(self, prompt: str, system_prompt: str | None = None) -> str:
        """生成文本内容，屏蔽底层响应结构。"""

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        body = self.chat(messages)
        choices = body.get("choices") or []
        if not choices:
            return ""
        message = choices[0].get("message") or {}
        return message.get("content") or ""
