from pydantic import BaseModel
from typing import Any, Optional


class ApiResponse(BaseModel):
    code: int = 0
    message: str = "success"
    data: Optional[Any] = None


def success(data: Any = None, message: str = "success") -> ApiResponse:
    return ApiResponse(code=0, message=message, data=data)


def error(code: int = 5001, message: str = "系统内部错误", data: Any = None) -> ApiResponse:
    return ApiResponse(code=code, message=message, data=data)
