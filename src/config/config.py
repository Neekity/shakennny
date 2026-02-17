"""Configuration management for tech news curation system.

Loads and validates configuration from YAML files using Pydantic.
"""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, field_validator


class SourceConfig(BaseModel):
    """Configuration for a content source."""

    enabled: bool = True
    max_items: int = Field(default=30, gt=0)
    min_score: int | None = Field(default=None, ge=0)
    min_upvotes: int | None = Field(default=None, ge=0)
    subreddits: list[str] | None = None
    tags: list[str] | None = None
    feeds: list[dict[str, str]] | None = None


class ScoringCriterion(BaseModel):
    """Scoring criterion configuration."""

    weight: int = Field(ge=0, le=100)
    description: str


class ScoringConfig(BaseModel):
    """Scoring configuration."""

    model: str = "claude-3-5-sonnet-20241022"
    batch_size: int = Field(default=10, gt=0)
    min_score: int = Field(default=70, ge=0, le=100)
    cache_days: int = Field(default=7, ge=0)
    criteria: dict[str, ScoringCriterion]

    @field_validator("criteria")
    @classmethod
    def validate_weights(cls, v: dict[str, ScoringCriterion]) -> dict[str, ScoringCriterion]:
        """Validate that criterion weights sum to 100."""
        total_weight = sum(criterion.weight for criterion in v.values())
        if total_weight != 100:
            raise ValueError(f"Criterion weights must sum to 100, got {total_weight}")
        return v


class PublishingConfig(BaseModel):
    """Publishing configuration."""

    top_n: int = Field(default=8, gt=0)
    max_per_source: int = Field(default=3, gt=0)
    min_diversity_score: float = Field(default=0.3, ge=0.0, le=1.0)
    thread_intro: str = "🚀 Daily Tech Digest - Top articles curated by AI"


class DeduplicationConfig(BaseModel):
    """Deduplication configuration."""

    title_similarity_threshold: float = Field(default=0.85, ge=0.0, le=1.0)
    url_match: bool = True
    content_hash: bool = True


class LoggingConfig(BaseModel):
    """Logging configuration."""

    level: str = "INFO"
    format: str = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"


class PromptsConfig(BaseModel):
    """Prompts configuration."""

    scoring_prompt: str
    thread_intro_template: str
    article_tweet_template: str
    thread_outro_template: str


@dataclass(frozen=True)
class Config:
    """Immutable configuration container."""

    sources: dict[str, SourceConfig]
    scoring: ScoringConfig
    publishing: PublishingConfig
    deduplication: DeduplicationConfig
    logging: LoggingConfig
    prompts: PromptsConfig


def _load_yaml(file_path: Path) -> dict[str, Any]:
    """Load YAML file with error handling."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError:
        return {}
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML in {file_path}: {e}") from e


@lru_cache(maxsize=1)
def get_config() -> Config:
    """Load and cache configuration from YAML files.

    Returns:
        Immutable Config object with validated configuration.

    Raises:
        ValueError: If configuration is invalid.
    """
    base_dir = Path(__file__).parent.parent.parent / "config"

    # Load all YAML files
    config_data = _load_yaml(base_dir / "config.yaml")
    prompts_data = _load_yaml(base_dir / "prompts.yaml")

    # Parse and validate with Pydantic
    sources_config = {
        name: SourceConfig(**cfg)
        for name, cfg in config_data.get("sources", {}).items()
    }

    scoring_config = ScoringConfig(**config_data.get("scoring", {}))
    publishing_config = PublishingConfig(**config_data.get("publishing", {}))
    deduplication_config = DeduplicationConfig(**config_data.get("deduplication", {}))
    logging_config = LoggingConfig(**config_data.get("logging", {}))
    prompts_config = PromptsConfig(**prompts_data)

    return Config(
        sources=sources_config,
        scoring=scoring_config,
        publishing=publishing_config,
        deduplication=deduplication_config,
        logging=logging_config,
        prompts=prompts_config,
    )
