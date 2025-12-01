"""Validation checkers for the blogger agent."""

from typing import AsyncGenerator

from google.adk.agents import BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event, EventActions


class OutlineValidationChecker(BaseAgent):
    """Validates that a blog outline exists in the session state."""

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        """Check if blog_outline exists in state and escalate if found.

        Args:
            ctx: The invocation context.

        Yields:
            Event with escalation if outline is found.
        """
        if "blog_outline" in ctx.session.state:
            yield Event(
                author=self.name,
                actions=EventActions(escalate=True),
            )
        else:
            yield Event(author=self.name)


class BlogPostValidationChecker(BaseAgent):
    """Validates that a blog post exists in the session state."""

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        """Check if blog_post exists in state and escalate if found.

        Args:
            ctx: The invocation context.

        Yields:
            Event with escalation if blog post is found.
        """
        if "blog_post" in ctx.session.state:
            yield Event(
                author=self.name,
                actions=EventActions(escalate=True),
            )
        else:
            yield Event(author=self.name)
