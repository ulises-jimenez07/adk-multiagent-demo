# ADK Multi-Agent Demo

A multi-agent system built with Google Agent Development Kit (ADK) for compliance investigations. Demonstrates how specialized AI agents can work together to gather data, analyze risks, and generate reports.

## Overview

This project shows how to build a coordinated multi-agent system where each agent has a specific role:

```mermaid
flowchart TD
    User([User])
    Coordinator[Coordinator Agent<br/>user interface]
    Report[Report Agent<br/>orchestration + report generation]

    subgraph Parallel[Parallel Agent]
        KYC[KYC Agent]
        SQL[SQL Agent]
    end

    BQ1[(BigQuery<br/>customer profiles)]
    BQ2[(BigQuery<br/>transactions)]

    User --> Coordinator
    Coordinator --> Report
    Report --> Parallel
    KYC --> BQ1
    SQL --> BQ2
```

## Agents

### Coordinator Agent
User-facing interface that parses requests and routes them to the Report Agent. Handles conversation flow and presents results.

### Report Agent
Orchestrates investigations by gathering data from KYC and SQL agents in parallel, then synthesizes findings into compliance reports.

### KYC Agent
Retrieves customer compliance profiles from BigQuery: risk ratings, PEP status, sanction flags, and documentation status.

### SQL Agent
Analyzes transaction patterns from BigQuery: anomaly scores, fraud indicators, and suspicious activity patterns.

## How It Works

1. User submits an investigation request
2. Coordinator validates the request and routes to Report Agent
3. Report Agent triggers parallel data gathering:
   - KYC Agent queries customer profile
   - SQL Agent analyzes transactions
4. Report Agent combines findings and assesses risk level
5. Report Agent generates investigation report
6. Coordinator presents results to user

## Setup

### Prerequisites

- Python 3.8+
- Google Cloud project with BigQuery enabled
- `gcloud` CLI authenticated

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/adk-multiagent-demo.git
cd adk-multiagent-demo

# Install dependencies
pip install google-adk google-genai google-cloud-bigquery python-dotenv

# Set up environment
cp .env.example .env
# Edit .env with your GCP project ID

# Authenticate with Google Cloud
gcloud auth application-default login
```

### Configuration

Edit `.env` with your settings:

```bash
GCP_PROJECT_ID=your-project-id
GCP_REGION=us-central1
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
BQ_DATASET_ID=fraud_detection
```

### Data Setup

Follow [docs/fraud_detection_setup.md](docs/fraud_detection_setup.md) to set up BigQuery tables for KYC profiles and transactions.

## Usage

### Run with ADK Dev Server

```bash
adk web coordinator_agent
```

### Run Standalone

```bash
python coordinator_agent/agent.py
```

### Example Queries

```python
from coordinator_agent.agent import call_agent

# Investigate a customer
call_agent("Investigate Customer 1009")

# Generate a report
call_agent("Generate report for Customer 2045")

# Check risk level
call_agent("What's the risk level for Customer 3000?")
```

## Project Structure

```
adk-multiagent-demo/
├── coordinator_agent/
│   ├── agent.py
│   ├── instruction.txt
│   └── description.txt
├── report_agent/
│   ├── agent.py
│   ├── instruction.txt
│   └── description.txt
├── kyc_agent/
│   ├── agent.py
│   ├── instruction.txt
│   └── description.txt
├── sql_agent/
│   ├── agent.py
│   ├── instruction.txt
│   └── description.txt
├── utils/
│   └── file_loader.py
├── docs/
│   └── fraud_detection_setup.md
├── .env.example
├── requirements.txt
└── README.md
```

## Key Concepts Demonstrated

### Agent Orchestration
The Report Agent uses `ParallelAgent` to execute KYC and SQL agents concurrently, improving performance.

### Separation of Concerns
Each agent has a focused role:
- Coordinator: User interaction
- Report: Business logic and report generation
- KYC: Customer data retrieval
- SQL: Transaction analysis

### Tool Integration
KYC and SQL agents use `BigQueryToolset` for secure, read-only database access.

## Extending the System

### Adding a New Agent

1. Create a new directory with `agent.py`, `instruction.txt`, `description.txt`
2. Import and add to the appropriate parent agent's sub_agents list
3. Update the parent agent's instructions to include the new capability

### Adding Data Sources

1. Configure appropriate toolset in your agent
2. Update the agent's instructions to describe the new data source
3. Test standalone before integrating

## License

MIT License - see [LICENSE](LICENSE)

## Acknowledgments

Developed in collaboration with [robsanmx](https://github.com/robsanmx).

Built with [Google Agent Development Kit (ADK)](https://github.com/google/adk-python).

## Disclaimer

This is an educational demonstration. The data and scenarios are fictional. Do not use for actual compliance or regulatory reporting without proper customization and legal review.
