"""
Application configuration using Pydantic BaseSettings.

Loads GROQ_API_KEY and DATABASE_URL from environment variables or .env file.
The API key is never logged, serialized, or returned in any response.
"""

from pydantic_settings import BaseSettings
from pydantic import Field, SecretStr


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    Attributes:
        GROQ_API_KEY: Secret API key for Groq LLM service. Never logged or exposed.
        DATABASE_URL: SQLAlchemy-compatible database connection string.
                      Defaults to a local SQLite database.
    """

    GROQ_API_KEY: SecretStr = Field(
        ...,
        description="Groq API key for LLM access. Never log or return this value.",
    )
    DATABASE_URL: str = Field(
        default="sqlite:///./hcp_crm.db",
        description="SQLAlchemy database URL. Supports SQLite and PostgreSQL.",
    )

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }

    def __repr__(self) -> str:
        """Override repr to prevent accidental API key leakage."""
        return f"Settings(DATABASE_URL={self.DATABASE_URL!r}, GROQ_API_KEY=***)"

    def __str__(self) -> str:
        """Override str to prevent accidental API key leakage."""
        return self.__repr__()


def get_settings() -> Settings:
    """
    Factory function to create a Settings instance.

    Returns:
        Settings: Validated application settings.
    """
    return Settings()
