import logging
import time
from typing import Any

from langchain.callbacks.base import BaseCallbackHandler
from opentelemetry import trace

logger = logging.getLogger(__name__)


class ObservabilityCallbackHandler(BaseCallbackHandler):
    """LangChain callback that records pipeline steps as OpenTelemetry spans."""

    def __init__(self):
        self._spans: dict[str, tuple[trace.Span, float]] = {}

    def on_llm_start(
        self, serialized: dict[str, Any], prompts: list[str], **kwargs: Any,
    ) -> None:
        tracer = trace.get_tracer(__name__)
        span = tracer.start_span("llm_generate")
        span.set_attribute("prompts_count", len(prompts))
        run_id = str(kwargs.get("run_id", ""))
        self._spans[run_id] = (span, time.time())

    def on_llm_end(self, response: Any, **kwargs: Any) -> None:
        run_id = str(kwargs.get("run_id", ""))
        if run_id in self._spans:
            span, start = self._spans.pop(run_id)
            duration = time.time() - start
            span.set_attribute("duration_seconds", duration)
            span.set_attribute("status", "success")
            span.end()

    def on_llm_error(self, error: Any, **kwargs: Any) -> None:
        run_id = str(kwargs.get("run_id", ""))
        if run_id in self._spans:
            span, start = self._spans.pop(run_id)
            span.set_attribute("status", "error")
            span.set_attribute("error", str(error))
            span.end()

    def on_chain_start(
        self, serialized: dict[str, Any], inputs: dict[str, Any], **kwargs: Any,
    ) -> None:
        tracer = trace.get_tracer(__name__)
        chain_name = serialized.get("name", "chain")
        span = tracer.start_span(chain_name)
        run_id = str(kwargs.get("run_id", ""))
        self._spans[run_id] = (span, time.time())

    def on_chain_end(self, outputs: dict[str, Any], **kwargs: Any) -> None:
        run_id = str(kwargs.get("run_id", ""))
        if run_id in self._spans:
            span, start = self._spans.pop(run_id)
            span.set_attribute("duration_seconds", time.time() - start)
            span.end()

    def on_chain_error(self, error: Any, **kwargs: Any) -> None:
        run_id = str(kwargs.get("run_id", ""))
        if run_id in self._spans:
            span, start = self._spans.pop(run_id)
            span.set_attribute("error", str(error))
            span.end()


class RAGPipelineTracer:
    """Manual tracer for RAG pipeline steps."""

    def __init__(self):
        self.tracer = trace.get_tracer(__name__)
        self._spans: dict[str, tuple[trace.Span, float]] = {}

    def start_step(self, step_name: str, attributes: dict[str, Any] | None = None) -> str:
        span = self.tracer.start_span(step_name)
        if attributes:
            for k, v in attributes.items():
                span.set_attribute(k, v)
        span_id = step_name
        self._spans[span_id] = (span, time.time())
        return span_id

    def end_step(self, step_name: str, attributes: dict[str, Any] | None = None) -> None:
        if step_name in self._spans:
            span, start = self._spans.pop(step_name)
            span.set_attribute("duration_seconds", time.time() - start)
            if attributes:
                for k, v in attributes.items():
                    span.set_attribute(k, v)
            span.end()

    def end_step_error(self, step_name: str, error: str) -> None:
        if step_name in self._spans:
            span, start = self._spans.pop(step_name)
            span.set_attribute("status", "error")
            span.set_attribute("error", error)
            span.end()
