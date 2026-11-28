import os
from collections.abc import Mapping

REQUIRED_SETTINGS = (
    "FINNHUB_API_KEY",
    "ANTHROPIC_API_KEY",
    "DATABASE_URL",
    "SESSION_COOKIE_SECURE",
    "IB_TRADING_MODE",
    "AGENT_SCHEDULER_ENABLED",
    "AGENT_MAX_TOTAL_EUR",
    "AGENT_MAX_MONTHLY_EUR",
    "AGENT_MAX_TRADE_EUR",
)
PLACEHOLDER_PREFIX = "your_"


class ConfigurationError(RuntimeError):
    pass


def missing_settings(environ: Mapping[str, str]) -> list[str]:
    return [
        name for name in REQUIRED_SETTINGS
        if not environ.get(name, "").strip() or environ[name].strip().startswith(PLACEHOLDER_PREFIX)
    ]


def require_settings(environ: Mapping[str, str] = os.environ) -> None:
    missing = missing_settings(environ)
    if missing:
        raise ConfigurationError(
            f"Missing required settings: {', '.join(missing)}. "
            "Copy .env.example to .env and fill them in (see README, Configuration)."
        )
