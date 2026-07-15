import logging
from dataclasses import dataclass

from langchain.schema import BaseMessage, HumanMessage, SystemMessage
from langchain_community.chat_models import ChatOpenAI

from app.config import settings

logger = logging.getLogger(__name__)


@dataclass
class LLMResult:
    text: str
    prompt_tokens: int
    completion_tokens: int


_llm: ChatOpenAI | None = None


def get_llm() -> ChatOpenAI:
    global _llm
    if _llm is None:
        _llm = ChatOpenAI(
            model=settings.deepseek_model,
            openai_api_key=settings.deepseek_api_key,
            openai_api_base=settings.deepseek_base_url,
            temperature=0.3,
            max_tokens=1024,
            request_timeout=15,
        )
    return _llm


def generate(system_prompt: str, user_message: str) -> LLMResult:
    llm = get_llm()
    messages: list[BaseMessage] = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_message),
    ]
    response = llm.invoke(messages)
    content = response.content if hasattr(response, "content") else str(response)
    usage = {}
    if hasattr(response, "response_metadata") and "token_usage" in response.response_metadata:
        usage = response.response_metadata["token_usage"]
    return LLMResult(
        text=str(content).strip(),
        prompt_tokens=usage.get("prompt_tokens", 0),
        completion_tokens=usage.get("completion_tokens", 0),
    )
