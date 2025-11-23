import os
import sys
import asyncio
from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, project_root)

from utils.file_loader import load_file
from report_agent.agent import root_agent as report_agent

# Load environment variables from project root
load_dotenv(os.path.join(project_root, ".env"))

# Get project configuration
project_id = os.getenv("GCP_PROJECT_ID")
region = os.getenv("GCP_REGION", "us-central1")

# Get the agent directory for loading files
agent_dir = os.path.dirname(__file__)

# Create the Coordinator Agent
# This is the user-facing front-end agent that routes ALL requests to the Report Agent
# The Report Agent then decides whether to generate SAR, No-Risk Report, or just return risk assessment
root_agent = LlmAgent(
    model='gemini-2.5-flash',
    name='coordinator_agent',
    description=load_file(os.path.join(agent_dir, 'description.txt')),
    instruction=load_file(os.path.join(agent_dir, 'instruction.txt')),
    sub_agents=[
        report_agent,      # Single entry point for all investigations and reports
    ],
)


# Optional: Helper function for standalone testing
def call_agent(query):
    """
    Helper function to call the agent with a query in standalone mode.
    Only used when running the module directly (not via ADK dev server).
    """
    # Define constants for the application
    APP_NAME = "coordinator_agent_app"
    USER_ID = "compliance_user"
    SESSION_ID = "coordinator_session_1"

    # Session and Runner setup
    session_service = InMemorySessionService()

    # Create session using async context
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


# Test queries (only runs when executing directly)
if __name__ == "__main__":
    # Example 1: Direct SAR request
    # call_agent("Generate SAR for Customer 1009")

    # Example 2: Exploratory investigation
    # call_agent("Check Customer 1009 for any compliance issues")

    # Example 3: Risk assessment
    # call_agent("What's the risk level for Customer 1009?")

    # Example 4: General greeting
    call_agent("Hello, I need help with an AML investigation")
