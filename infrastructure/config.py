from dataclasses import dataclass
from os import environ

from dotenv import load_dotenv

from domain.exceptions import ConfigurationError


load_dotenv()


@dataclass(frozen=True)
class Settings:
    discord_token: str
    guild_id: int
    forum_channel_id: int
    backend_server_url: str
    verification_location: str
    output_logging: str | None

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            discord_token=_require_str("DISCORD_TOKEN"),
            guild_id=_require_int("GUILD_ID"),
            forum_channel_id=_require_int("FORUM_CHANNEL_ID"),
            backend_server_url=_require_str("BACKEND_SERVER_URL"),
            verification_location=_require_str("VERIFICATION_LOCATION"),
            output_logging=_optional_str("OUTPUT_LOGGING"),
        )


def _optional_str(name: str) -> str | None:
    value = environ.get(name)
    return value if value and value.strip() else None


def _require_str(name: str) -> str:
    value = environ.get(name)
    if value is None or not value.strip():
        raise ConfigurationError(f"Missing required environment variable: {name}")
    return value


def _require_int(name: str) -> int:
    value = environ.get(name)
    if value is None or not value.strip():
        raise ConfigurationError(f"Missing required environment variable: {name}")

    try:
        return int(value)
    except ValueError as exc:
        raise ConfigurationError(f"Environment variable {name} must be an integer") from exc
