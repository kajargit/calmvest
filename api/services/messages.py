from dataclasses import dataclass, field

from fastapi import HTTPException


@dataclass(frozen=True)
class Message:
    code: str
    params: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {"code": self.code, "params": self.params}


def message(code: str, **params) -> Message:
    return Message(code, params)


class CodedError(Exception):
    def __init__(self, code: str, **params):
        super().__init__(code)
        self.message = Message(code, params)


def http_error(status_code: int, code: str, **params) -> HTTPException:
    return HTTPException(status_code=status_code, detail=Message(code, params).as_dict())


def http_error_from(status_code: int, error: CodedError) -> HTTPException:
    return HTTPException(status_code=status_code, detail=error.message.as_dict())
