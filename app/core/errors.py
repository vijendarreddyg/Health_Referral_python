from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette import status


class AppError(Exception):
    def __init__(
        self,
        message: str,
        code: str = "APP_ERROR",
        http_status: int = status.HTTP_400_BAD_REQUEST,
        data: Any | None = None,
    ) -> None:
        self.message = message
        self.code = code
        self.http_status = http_status
        self.data = data


def not_found(message: str, code: str) -> AppError:
    return AppError(message, code, status.HTTP_404_NOT_FOUND)


def unauthorized(message: str = "Unauthorized", code: str = "UNAUTHORIZED") -> AppError:
    return AppError(message, code, status.HTTP_401_UNAUTHORIZED)


def forbidden(message: str = "Access denied", code: str = "FORBIDDEN") -> AppError:
    return AppError(message, code, status.HTTP_403_FORBIDDEN)


def conflict(message: str, code: str, data: Any | None = None) -> AppError:
    return AppError(message, code, status.HTTP_409_CONFLICT, data)


def unprocessable(message: str, code: str, data: Any | None = None) -> AppError:
    return AppError(message, code, status.HTTP_422_UNPROCESSABLE_ENTITY, data)


def too_many_requests(message: str, code: str, data: Any | None = None) -> AppError:
    return AppError(message, code, status.HTTP_429_TOO_MANY_REQUESTS, data)


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        body: dict[str, Any] = {"error": {"code": exc.code, "message": exc.message}}
        if exc.data is not None:
            body["error"]["data"] = exc.data
        return JSONResponse(status_code=exc.http_status, content=body)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Invalid request",
                    "data": exc.errors(),
                }
            },
        )

