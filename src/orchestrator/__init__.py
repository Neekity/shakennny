"""Orchestrator module for tech news curation pipeline.

Provides the main CurationPipeline class that coordinates all components.
"""

from src.orchestrator.pipeline import CurationPipeline, PipelineResult

__all__ = ["CurationPipeline", "PipelineResult"]
