"""Article processing pipeline components.

This module provides processors for normalizing, deduplicating, and enriching articles.
"""

from src.processors.deduplicator import Deduplicator
from src.processors.enricher import ContentEnricher
from src.processors.normalizer import normalize_article

__all__ = ["normalize_article", "Deduplicator", "ContentEnricher"]
