from functools import lru_cache

import anthropic
import finnhub
import requests
from fastapi import HTTPException

from services.claude_service import ClaudeService
from services.finnhub_service import FinnhubService
from services.messages import message

CHECK_TIMEOUT_SECONDS = 10
FINNHUB_CHECK_SYMBOL = "AAPL"
REJECTED_STATUS_CODES = frozenset({401, 403})
CLIENT_CACHE_SIZE = 8


class ApiKeyMissing(HTTPException):
    def __init__(self, provider: str):
        super().__init__(status_code=409, detail=message("api_key_missing", provider=provider).as_dict())
        self.provider = provider


@lru_cache(maxsize=CLIENT_CACHE_SIZE)
def _finnhub_service(api_key: str) -> FinnhubService:
    return FinnhubService(finnhub.Client(api_key=api_key))


@lru_cache(maxsize=CLIENT_CACHE_SIZE)
def _anthropic_client(api_key: str) -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=api_key)


class ProviderClients:
    def __init__(self, keys: dict[str, str]):
        self._keys = keys

    def _key(self, provider: str) -> str:
        key = self._keys.get(provider)
        if not key:
            raise ApiKeyMissing(provider)
        return key

    @property
    def finnhub(self) -> FinnhubService:
        return _finnhub_service(self._key("finnhub"))

    @property
    def anthropic_client(self) -> anthropic.Anthropic:
        return _anthropic_client(self._key("anthropic"))

    @property
    def claude(self) -> ClaudeService:
        return ClaudeService(self.anthropic_client)


class ApiKeyRejected(Exception):
    pass


class ProviderUnreachable(Exception):
    pass


def check_finnhub(api_key: str) -> None:
    client = finnhub.Client(api_key=api_key)
    try:
        client.quote(FINNHUB_CHECK_SYMBOL)
    except finnhub.FinnhubAPIException as e:
        if e.status_code in REJECTED_STATUS_CODES:
            raise ApiKeyRejected() from e
        raise ProviderUnreachable() from e
    except (finnhub.FinnhubRequestException, requests.RequestException) as e:
        raise ProviderUnreachable() from e
    finally:
        client.close()


def check_anthropic(api_key: str) -> None:
    client = anthropic.Anthropic(api_key=api_key, timeout=CHECK_TIMEOUT_SECONDS, max_retries=0)
    try:
        client.models.list(limit=1)
    except (anthropic.AuthenticationError, anthropic.PermissionDeniedError) as e:
        raise ApiKeyRejected() from e
    except (anthropic.APIStatusError, anthropic.APIConnectionError) as e:
        raise ProviderUnreachable() from e
    finally:
        client.close()


CHECKS = {"finnhub": check_finnhub, "anthropic": check_anthropic}


def check_key(provider: str, api_key: str) -> None:
    CHECKS[provider](api_key)
