import os
import sys
import asyncio
from dotenv import load_dotenv
from google.adk.agents import LlmAgent, ParallelAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, project_root)

from utils.file_loader import load_file
from kyc_agent.agent import root_agent as kyc_agent
from sql_agent.agent import root_agent as sql_agent

# Load environment variables from project root
load_dotenv(os.path.join(project_root, ".env"))

# Get project configuration
project_id = os.getenv("GCP_PROJECT_ID")
region = os.getenv("GCP_REGION", "us-central1")

# Get the agent directory for loading files
agent_dir = os.path.dirname(__file__)

# Create a parallel agent to gather data from both sources simultaneously
parallel_data_gatherer = ParallelAgent(
    name='parallel_data_gatherer',
    description='Gathers customer data from multiple sources in parallel',
    sub_agents=[
        kyc_agent,   # Customer compliance profiles
        sql_agent    # Transaction analysis
    ],
)

# Create the Report Agent
# Orchestrates data gathering and generates compliance investigation reports
root_agent = LlmAgent(
    model='gemini-2.5-flash',
    name='report_agent',
    description=load_file(os.path.join(agent_dir, 'description.txt')),
    instruction=load_file(os.path.join(agent_dir, 'instruction.txt')),
    sub_agents=[
        parallel_data_gatherer
    ],
)


def call_agent(query):
    """Helper function for standalone testing."""
    APP_NAME = "report_agent_app"
    USER_ID = "analyst_user"
    SESSION_ID = "report_session_1"

    session_service = InMemorySessionService()

    async def run_query():
        await session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
        )

        runner = Runner(
            agent=root_agent, app_name=APP_NAME, session_service=session_service
        )

        content = types.Content(role="user", parts=[types.Part(text=query)])
        events = runner.run(user_id=USER_ID, session_id=SESSION_ID, new_message=content)

        print(f"[user]: {query}")
        for event in events:
            if event.is_final_response():
                final_response = event.content.parts[0].text
                print(f"[{root_agent.name}]: {final_response}")

    asyncio.run(run_query())


if __name__ == "__main__":
    call_agent("Generate an investigation report for Customer 1009")
