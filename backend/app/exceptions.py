from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


ERROR_MESSAGES = {
    "INVALID_CREDENTIALS": "Email or password is incorrect.",
    "EMAIL_ALREADY_EXISTS": "Email already exists.",
    "WEAK_PASSWORD": "Password must be at least 8 characters.",
    "INVALID_INVITE_CODE": "Invite code is invalid.",
    "TOKEN_EXPIRED": "Token has expired.",
    "TOKEN_INVALID": "Token is invalid.",
    "NOT_YOUR_FAMILY": "You cannot access another family's data.",
    "NOT_YOUR_FEEDBACK": "You cannot modify this feedback.",
    "ADMIN_ONLY": "Admin permission is required.",
    "MOVIE_NOT_FOUND": "Movie was not found.",
    "MEMBER_NOT_FOUND": "Member was not found.",
    "MEDIA_NOT_FOUND": "Media file was not found.",
    "JOB_NOT_FOUND": "Job was not found.",
    "FILE_TOO_LARGE": "File is too large.",
    "UNSUPPORTED_FORMAT": "File format is not supported.",
    "UNSUPPORTED_AUDIO_FORMAT": "Audio format is not supported.",
    "AUDIO_TOO_LARGE": "Audio file is too large.",
    "STORAGE_FULL": "Storage is full.",
    "EMPTY_CONTENT": "Feedback content or audio is required.",
    "NOT_ENOUGH_MEDIA": "At least 3 media files are required.",
    "QUOTA_EXCEEDED": "Generation quota exceeded.",
    "GROK_API_ERROR": "Grok API request failed.",
    "VALIDATION_ERROR": "Validation failed.",
    "INTERNAL_ERROR": "Internal server error.",
}


class ApiError(HTTPException):
    def __init__(
        self,
        status_code: int,
        code: str,
        message: str | None = None,
        details: dict | None = None,
    ) -> None:
        super().__init__(
            status_code=status_code,
            detail={
                "code": code,
                "message": message or ERROR_MESSAGES.get(code, "Request failed."),
                "details": details,
            },
        )


class InvalidCredentialsError(ApiError):
    def __init__(self) -> None:
        super().__init__(401, "INVALID_CREDENTIALS")


class EmailAlreadyExistsError(ApiError):
    def __init__(self, email: str) -> None:
        super().__init__(409, "EMAIL_ALREADY_EXISTS", details={"email": email})


class WeakPasswordError(ApiError):
    def __init__(self) -> None:
        super().__init__(422, "WEAK_PASSWORD")


class InvalidInviteCodeError(ApiError):
    def __init__(self, invite_code: str) -> None:
        super().__init__(404, "INVALID_INVITE_CODE", details={"invite_code": invite_code})


class TokenExpiredError(ApiError):
    def __init__(self) -> None:
        super().__init__(401, "TOKEN_EXPIRED")


class TokenInvalidError(ApiError):
    def __init__(self) -> None:
        super().__init__(401, "TOKEN_INVALID")


class MovieNotFoundError(ApiError):
    def __init__(self, movie_id: int) -> None:
        super().__init__(404, "MOVIE_NOT_FOUND", details={"movie_id": movie_id})


class MemberNotFoundError(ApiError):
    def __init__(self, member_id: int) -> None:
        super().__init__(404, "MEMBER_NOT_FOUND", details={"member_id": member_id})


class MediaNotFoundError(ApiError):
    def __init__(self, media_id: int) -> None:
        super().__init__(404, "MEDIA_NOT_FOUND", details={"media_id": media_id})


class NotYourFamilyError(ApiError):
    def __init__(self) -> None:
        super().__init__(403, "NOT_YOUR_FAMILY")


class AdminOnlyError(ApiError):
    def __init__(self) -> None:
        super().__init__(403, "ADMIN_ONLY")


class NotYourFeedbackError(ApiError):
    def __init__(self) -> None:
        super().__init__(403, "NOT_YOUR_FEEDBACK")


class EmptyContentError(ApiError):
    def __init__(self) -> None:
        super().__init__(422, "EMPTY_CONTENT")


class UnsupportedAudioFormatError(ApiError):
    def __init__(self) -> None:
        super().__init__(400, "UNSUPPORTED_AUDIO_FORMAT")


class AudioTooLargeError(ApiError):
    def __init__(self) -> None:
        super().__init__(400, "AUDIO_TOO_LARGE")


def _error_response(status_code: int, code: str, message: str, details: dict | None = None) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"success": False, "error": {"code": code, "message": message, "details": details}},
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def api_error_handler(_: Request, exc: ApiError) -> JSONResponse:
        return _error_response(exc.status_code, exc.detail["code"], exc.detail["message"], exc.detail["details"])

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
        return _error_response(
            422,
            "VALIDATION_ERROR",
            ERROR_MESSAGES["VALIDATION_ERROR"],
            {"errors": jsonable_encoder(exc.errors())},
        )

    @app.exception_handler(HTTPException)
    async def http_error_handler(_: Request, exc: HTTPException) -> JSONResponse:
        detail = exc.detail if isinstance(exc.detail, dict) else {}
        return _error_response(
            exc.status_code,
            detail.get("code", "INTERNAL_ERROR"),
            detail.get("message", ERROR_MESSAGES["INTERNAL_ERROR"]),
            detail.get("details"),
        )
