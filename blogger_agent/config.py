"""Configuration for the blogger agent."""

from dataclasses import dataclass


@dataclass
class ResearchConfiguration:
    """Configuration for research-related models and parameters.

    Attributes:
        critic_model: Model for evaluation tasks.
        worker_model: Model for working/generation tasks.
        max_search_iterations: Maximum search iterations allowed.
    """

    critic_model: str = "gemini-2.0-flash"
    worker_model: str = "gemini-2.0-flash"
    max_search_iterations: int = 5


config = ResearchConfiguration()
