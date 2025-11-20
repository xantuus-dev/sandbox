"""Configuration management for Xantuus AI platform."""

import os
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # LLM Provider Configuration
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    google_api_key: Optional[str] = None

    # Default LLM Settings
    default_llm_provider: str = "openai"
    default_llm_model: str = "gpt-4-turbo-preview"
    default_temperature: float = 0.7
    max_iterations: int = 10
    agent_timeout: int = 300

    # Vector Database
    pinecone_api_key: Optional[str] = None
    pinecone_environment: Optional[str] = None
    chromadb_host: str = "localhost"
    chromadb_port: int = 8000

    # Database Configuration
    database_url: str = "postgresql://user:password@localhost:5432/xantuus_ai"
    redis_url: str = "redis://localhost:6379/0"

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = True
    secret_key: str = "change-this-to-a-secure-random-string"

    # Security
    enable_auth: bool = True
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Observability
    log_level: str = "INFO"
    enable_tracing: bool = True
    otel_exporter_otlp_endpoint: str = "http://localhost:4318"

    # Environment
    environment: str = "development"

    class Config:
        """Pydantic configuration."""

        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()
