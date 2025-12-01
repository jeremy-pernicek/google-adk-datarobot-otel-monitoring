"""
External Google ADK Agent Example with DataRobot OTEL Monitoring

This script demonstrates how to run a Google ADK agent locally while sending
OpenTelemetry traces to DataRobot for monitoring and observability.

Based on the pattern from external_agent_monitoring_lab:
https://github.com/austinchou-dr/external_agent_monitoring_lab

Requirements:
    pip install google-adk>=1.19.0 google-genai>=1.0.0 \
        opentelemetry-api opentelemetry-sdk \
        opentelemetry-exporter-otlp-proto-http \
        opentelemetry-instrumentation-httpx
"""

import asyncio
import os
import sys
from typing import Optional

# =============================================================================
# OpenTelemetry Imports
# =============================================================================
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

# =============================================================================
# Google ADK Imports
# =============================================================================
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types

# Add blogger_agent to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blogger_agent import root_agent

# =============================================================================
# Configuration
# =============================================================================
DATAROBOT_ENDPOINT = os.environ.get("DATAROBOT_ENDPOINT", "https://app.datarobot.com/api/v2")
DATAROBOT_API_TOKEN = os.environ.get("DATAROBOT_API_TOKEN", "")
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "")

# DataRobot deployment ID for OTEL traces
# Set via environment variable or replace with your deployment ID
DEPLOYMENT_ID = os.environ.get("DEPLOYMENT_ID", "")


def configure_datarobot_tracer(
    api_key: str,
    deployment_id: str,
    endpoint: str = "https://app.datarobot.com",
    debug: bool = False,
) -> trace.Tracer:
    """
    Configure OpenTelemetry to send traces to DataRobot.

    Args:
        api_key: DataRobot API token for authentication
        deployment_id: The DataRobot deployment ID to associate traces with
        endpoint: DataRobot API endpoint (without /api/v2)
        debug: If True, also print spans to console

    Returns:
        Configured tracer instance
    """
    # Clean up endpoint
    endpoint = endpoint.rstrip("/").replace("/api/v2", "")

    # Set up headers for DataRobot authentication
    headers = {
        "X-DataRobot-Entity-Id": f"deployment-{deployment_id}",
        "Authorization": f"Bearer {api_key}",
    }

    # Create OTLP exporter pointing to DataRobot
    otlp_exporter = OTLPSpanExporter(
        endpoint=f"{endpoint}/otel/v1/traces",
        headers=headers,
    )

    # Set up trace provider
    provider = TracerProvider()
    provider.add_span_processor(BatchSpanProcessor(otlp_exporter))

    # Optionally add console exporter for debugging
    if debug:
        provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))

    trace.set_tracer_provider(provider)

    print(f"OTEL configured to send traces to: {endpoint}/otel/v1/traces")
    print(f"Associated with deployment: {deployment_id}")

    return trace.get_tracer(__name__)


def initialize_instrumentors():
    """Initialize OpenTelemetry instrumentors for HTTP clients."""
    # Instrument HTTPX for tracing HTTP requests
    HTTPXClientInstrumentor().instrument()
    print("Initialized HTTPX instrumentor")

    # Note: google-genai instrumentation may require additional setup
    # The ADK has built-in tracing that we'll leverage


async def run_agent(prompt: str, tracer: trace.Tracer) -> str:
    """
    Run the Google ADK blogger agent with OTEL tracing.

    Args:
        prompt: The user prompt to send to the agent
        tracer: The configured OTEL tracer

    Returns:
        The agent's response text
    """
    with tracer.start_as_current_span("blogger_agent_invocation") as span:
        span.set_attribute("user.prompt", prompt[:200])  # Truncate for span attribute
        span.set_attribute("agent.name", "interactive_blogger_agent")

        # Initialize session service and runner
        session_service = InMemorySessionService()
        runner = Runner(
            agent=root_agent,
            app_name="blogger_agent",
            session_service=session_service,
        )

        # Create a session for this invocation
        user_id = "demo_user"
        session = await session_service.create_session(
            app_name="blogger_agent",
            user_id=user_id,
        )
        span.set_attribute("session.id", session.id)

        # Collect response parts
        response_parts: list[str] = []
        event_count = 0

        try:
            # Run the agent
            async for event in runner.run_async(
                user_id=user_id,
                session_id=session.id,
                new_message=genai_types.Content(
                    role="user",
                    parts=[genai_types.Part(text=prompt)]
                ),
            ):
                event_count += 1

                # Extract text from the event if available
                if hasattr(event, 'content') and event.content:
                    if hasattr(event.content, 'parts') and event.content.parts:
                        for part in event.content.parts:
                            if hasattr(part, 'text') and part.text:
                                response_parts.append(part.text)
                                # Print streaming output
                                print(part.text, end="", flush=True)

            print()  # Newline after streaming

        except Exception as e:
            span.set_attribute("error", True)
            span.set_attribute("error.message", str(e))
            raise

        # Build final response
        response = "".join(response_parts) if response_parts else "Agent completed without text response"

        # Add response metrics to span
        span.set_attribute("agent.event_count", event_count)
        span.set_attribute("agent.response_length", len(response))

        return response


async def main():
    """Main entry point for the example."""
    print("=" * 60)
    print("Google ADK Agent with DataRobot OTEL Monitoring")
    print("=" * 60)

    # Validate configuration
    if not DATAROBOT_API_TOKEN:
        print("ERROR: DATAROBOT_API_TOKEN environment variable not set")
        print("Please set it with: export DATAROBOT_API_TOKEN=your_token")
        sys.exit(1)

    if not GOOGLE_API_KEY:
        print("ERROR: GOOGLE_API_KEY environment variable not set")
        print("Please set it with: export GOOGLE_API_KEY=your_key")
        sys.exit(1)

    if not DEPLOYMENT_ID:
        print("ERROR: DEPLOYMENT_ID environment variable not set")
        print("Please set it with: export DEPLOYMENT_ID=your_deployment_id")
        sys.exit(1)

    # Set Google API key for ADK
    os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

    print(f"\nDataRobot Endpoint: {DATAROBOT_ENDPOINT}")
    print(f"Deployment ID: {DEPLOYMENT_ID}")
    print(f"Google API Key: {GOOGLE_API_KEY[:10]}...")

    # Configure OTEL tracer
    print("\n--- Configuring OTEL Tracer ---")
    tracer = configure_datarobot_tracer(
        api_key=DATAROBOT_API_TOKEN,
        deployment_id=DEPLOYMENT_ID,
        endpoint=DATAROBOT_ENDPOINT,
        debug=False,  # Set to True to see spans in console
    )

    # Initialize instrumentors
    print("\n--- Initializing Instrumentors ---")
    initialize_instrumentors()

    # Run the agent with a sample prompt
    print("\n--- Running Agent ---")
    prompt = "Hello! What can you help me with?"
    print(f"Prompt: {prompt}\n")
    print("Response:")

    response = await run_agent(prompt, tracer)

    print("\n--- Agent Complete ---")
    print(f"Response length: {len(response)} characters")

    # Give the exporter time to flush
    print("\nFlushing traces to DataRobot...")
    await asyncio.sleep(2)

    print("\nTraces should now be visible in DataRobot!")
    print(f"View at: https://app.datarobot.com/deployments/{DEPLOYMENT_ID}/traces")


if __name__ == "__main__":
    asyncio.run(main())
