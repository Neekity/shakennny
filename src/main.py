"""Entry point for the tech news curation system."""

import asyncio
import sys
from pathlib import Path
from typing import NoReturn

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import get_config
from src.orchestrator import CurationPipeline
from src.utils.logger import get_logger

logger = get_logger()


async def main() -> None:
    """
    Main entry point for the tech news curation pipeline.

    Loads configuration, initializes the pipeline, runs curation,
    and logs results. Handles errors gracefully.
    """
    try:
        logger.info("Starting tech news curation system")

        # Load configuration
        config = get_config()
        logger.info(f"Configuration loaded: {config.sources}")

        # Create and run pipeline
        pipeline = CurationPipeline(config)
        result = await pipeline.run()

        # Log summary
        logger.info("Pipeline execution completed")
        logger.info(f"Total articles fetched: {result.total_fetched}")
        logger.info(f"Articles after deduplication: {result.total_deduplicated}")
        logger.info(f"Articles scored: {result.total_scored}")
        logger.info(f"Top articles selected: {result.total_selected}")
        logger.info(f"Articles published: {result.total_published}")

        if result.errors:
            logger.warning(f"Pipeline completed with {len(result.errors)} errors:")
            for error in result.errors:
                logger.warning(f"  - {error}")
        else:
            logger.info("Pipeline completed successfully with no errors")

    except Exception as e:
        logger.error(f"Fatal error in main pipeline: {e}")
        raise


def run() -> NoReturn:
    """Run the async main function."""
    asyncio.run(main())


if __name__ == "__main__":
    run()
