from typing import Any


def success_response(message: str, data: Any = None, meta: dict | None = None) -> dict:
    return {"success": True, "message": message, "data": data, "meta": meta}
