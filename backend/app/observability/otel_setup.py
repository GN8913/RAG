import logging

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

logger = logging.getLogger(__name__)


def setup_otel() -> trace.Tracer:
    resource = Resource.create({"service.name": "tcm-rag-backend"})
    provider = TracerProvider(resource=resource)

    # Export spans to console (can be replaced with OTLP exporter)
    processor = BatchSpanProcessor(ConsoleSpanExporter())
    provider.add_span_processor(processor)

    trace.set_tracer_provider(provider)
    tracer = trace.get_tracer(__name__)
    logger.info("OpenTelemetry initialized")
    return tracer


_otel_initialized = False
_tracer: trace.Tracer | None = None


def get_tracer() -> trace.Tracer:
    global _otel_initialized, _tracer
    if not _otel_initialized:
        _tracer = setup_otel()
        _otel_initialized = True
    return _tracer  # type: ignore[return-value]
