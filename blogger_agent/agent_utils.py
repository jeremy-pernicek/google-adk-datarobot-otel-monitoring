"""Utility functions for agents."""

from google.adk.agents.callback_context import CallbackContext
from google.genai.types import Content


def suppress_output_callback(callback_context: CallbackContext) -> Content:
    """Suppresses the output of the agent by returning an empty Content object.

    Args:
        callback_context: The callback context from the agent.

    Returns:
        An empty Content object.
    """
    return Content()
