import uuid

from fastapi import Request


def get_request_id(request: Request) -> str:
    return str(uuid.uuid4())


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
