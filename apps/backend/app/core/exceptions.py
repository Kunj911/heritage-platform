from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from typing import Any

class AppException(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400, details: list[dict[str, Any]] | None = None) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or []
        super().__init__(self.message)

class NotFoundException(AppException):
    def __init__(self, message: str = "Resource not found", details: list[dict[str, Any]] | None = None) -> None:
        super().__init__("RESOURCE_NOT_FOUND", message, status.HTTP_404_NOT_FOUND, details)

class ValidationException(AppException):
    def __init__(self, message: str = "Validation failed", details: list[dict[str, Any]] | None = None) -> None:
        super().__init__("VALIDATION_FAILED", message, status.HTTP_422_UNPROCESSABLE_ENTITY, details)

class UnauthorizedException(AppException):
    def __init__(self, message: str = "Unauthorized access", details: list[dict[str, Any]] | None = None, extra: dict[str, Any] | None = None) -> None:
        merged_details = details or []
        if extra:
            merged_details.append({"extra": extra})
        super().__init__("UNAUTHORIZED", message, status.HTTP_401_UNAUTHORIZED, merged_details)

class ForbiddenException(AppException):
    def __init__(self, message: str = "Action forbidden", details: list[dict[str, Any]] | None = None) -> None:
        super().__init__("FORBIDDEN", message, status.HTTP_403_FORBIDDEN, details)

async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details
            }
        }
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    details = []
    for error in exc.errors():
        loc = error["loc"]
        details.append({
            "field": " -> ".join([str(x) for x in loc[1:]]) or "payload",
            "issue": error["msg"]
        })
    is_uuid_path_error = any(
        "uuid" in str(error.get("msg", "")).lower()
        and "path" in str(loc).lower()
        for error in exc.errors()
        for loc in [error.get("loc", [])]
    )
    if is_uuid_path_error:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "error": {
                    "code": "RESOURCE_NOT_FOUND",
                    "message": "The requested resource was not found",
                    "details": [],
                }
            }
        )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "code": "VALIDATION_FAILED",
                "message": "Payload validation failed constraints",
                "details": details
            }
        }
    )
