# Google ADK Agent Monitoring with DataRobot

Monitor Google ADK agents with DataRobot using OpenTelemetry. This repository demonstrates how to send OTEL traces from external AI agents to DataRobot for enterprise monitoring and governance.

## Overview

This example shows how to:
1. **Run a Google ADK agent locally** while sending traces to DataRobot
2. **Configure OpenTelemetry** to export traces to DataRobot's OTEL endpoint
3. **Monitor agent activity** through DataRobot's observability features

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Your Environment                            │
│  ┌──────────────────┐    ┌──────────────────────────────────┐  │
│  │  Google ADK      │    │  OpenTelemetry Tracer            │  │
│  │  Blogger Agent   │───▶│  - BatchSpanProcessor            │  │
│  │  (Local)         │    │  - OTLPSpanExporter (HTTP)       │  │
│  └──────────────────┘    └──────────────┬───────────────────┘  │
└─────────────────────────────────────────┼───────────────────────┘
                                          │
                                          │ HTTPS (OTLP/HTTP)
                                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                       DataRobot                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  OTEL Endpoint: /otel/v1/traces                          │  │
│  │  Headers:                                                 │  │
│  │    - X-DataRobot-Entity-Id: deployment-{deployment_id}   │  │
│  │    - Authorization: Bearer {api_token}                   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              │                                  │
│                              ▼                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Deployment Dashboard                                     │  │
│  │  - Trace visualization                                    │  │
│  │  - Performance metrics                                    │  │
│  │  - Error tracking                                         │  │
│  │  - Governance & compliance                                │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Prerequisites

- Python 3.10+
- Google API Key (for Gemini access)
- DataRobot account with API access
- A DataRobot deployment to receive traces

## Quick Start (5 minutes)

### 1. Clone the repository

```bash
git clone https://github.com/jeremy-pernicek/google-adk-datarobot-otel-monitoring.git
cd google-adk-datarobot-otel-monitoring
```

### 2. Set up environment

```bash
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure credentials

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your credentials
# - DATAROBOT_API_TOKEN: Your DataRobot API token
# - GOOGLE_API_KEY: Your Google API key for Gemini
# - DEPLOYMENT_ID: Your DataRobot deployment ID
```

### 4. Run the example

```bash
# Load environment variables
source .env  # Or set them manually

# Run the Python script
python external_google_adk_agent_example.py
```

## Repository Structure

```
├── README.md                              # This file
├── requirements.txt                       # Python dependencies
├── .env.example                           # Template for credentials
├── blogger_agent/                         # Example Google ADK agent
│   ├── __init__.py
│   ├── agent.py                           # Root agent definition
│   ├── config.py                          # Agent configuration
│   ├── tools.py                           # Custom tools
│   └── sub_agents/                        # Sub-agent definitions
│       ├── blog_planner.py
│       ├── blog_writer.py
│       ├── blog_editor.py
│       └── social_media_writer.py
├── external_google_adk_agent_example.py   # Python script with OTEL
├── external_google_adk_agent_example.ipynb # Jupyter notebook version
└── deployed_google_adk_agent_demo.ipynb   # Demo for calling deployed agent
```

## Detailed Configuration

### OpenTelemetry Setup

The key to sending traces to DataRobot is configuring the OTLP HTTP exporter with the correct headers:

```python
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

def configure_datarobot_tracer(api_key: str, deployment_id: str, endpoint: str):
    # Clean up endpoint (remove /api/v2 if present)
    endpoint = endpoint.rstrip("/").replace("/api/v2", "")

    # Configure headers for DataRobot authentication
    headers = {
        "X-DataRobot-Entity-Id": f"deployment-{deployment_id}",
        "Authorization": f"Bearer {api_key}",
    }

    # Create OTLP exporter
    otlp_exporter = OTLPSpanExporter(
        endpoint=f"{endpoint}/otel/v1/traces",
        headers=headers,
    )

    # Set up trace provider
    provider = TracerProvider()
    provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
    trace.set_tracer_provider(provider)

    return trace.get_tracer(__name__)
```

### Adding Custom Span Attributes

You can add custom attributes to your spans for better observability:

```python
with tracer.start_as_current_span("agent_invocation") as span:
    span.set_attribute("user.prompt", prompt[:200])
    span.set_attribute("agent.name", "my_agent")
    span.set_attribute("session.id", session_id)

    # Run your agent here
    response = await run_agent(prompt)

    span.set_attribute("response.length", len(response))
```

## Running the Examples

### Option 1: Python Script

```bash
# Set environment variables
export DATAROBOT_API_TOKEN="your_token"
export GOOGLE_API_KEY="your_google_key"
export DEPLOYMENT_ID="your_deployment_id"

# Run the script
python external_google_adk_agent_example.py
```

### Option 2: Jupyter Notebook

```bash
# Start Jupyter
jupyter notebook

# Open external_google_adk_agent_example.ipynb
# Update credentials in the configuration cells
# Run all cells
```

### Option 3: Call Deployed Agent

If you have deployed the agent to DataRobot, use the `deployed_google_adk_agent_demo.ipynb` notebook to interact with it via the OpenAI-compatible API.

## Adapting for Your Own Agent

To monitor your own Google ADK agent:

1. **Replace the `blogger_agent/`** directory with your agent
2. **Update the import** in the example script:
   ```python
   from your_agent import root_agent
   ```
3. **Modify span attributes** as needed for your use case

## DataRobot Setup

### Creating a Deployment for OTEL Traces

1. Log in to DataRobot
2. Navigate to **Model Registry** or create a new **Use Case**
3. Create a deployment (this can be a placeholder deployment or an actual agent deployment)
4. Copy the **Deployment ID** from the deployment URL or settings
5. Use this ID in your OTEL configuration

### Viewing Traces

After running the example:
1. Go to your deployment in DataRobot
2. Navigate to the **Traces** or **Observability** tab
3. View the traces sent from your external agent

## Troubleshooting

### Traces not appearing in DataRobot

1. **Check credentials**: Ensure `DATAROBOT_API_TOKEN` is valid
2. **Verify deployment ID**: The deployment must exist and be accessible
3. **Allow time for flush**: The BatchSpanProcessor batches traces; wait a few seconds after your code completes
4. **Enable debug mode**: Set `debug=True` in `configure_datarobot_tracer()` to see spans in console

### Network errors

If running in a restricted environment (e.g., DataRobot notebooks), ensure the following domains are allowed:
- `app.datarobot.com` (or your DataRobot endpoint)
- `generativelanguage.googleapis.com` (for Gemini API)

### Import errors

Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

## Resources

- [DataRobot Documentation](https://docs.datarobot.com/)
- [Google ADK Documentation](https://google.github.io/adk-docs/)
- [OpenTelemetry Python Documentation](https://opentelemetry.io/docs/languages/python/)
- [External Agent Monitoring Lab](https://github.com/austinchou-dr/external_agent_monitoring_lab) - Original inspiration

## License

MIT License - See LICENSE file for details.
