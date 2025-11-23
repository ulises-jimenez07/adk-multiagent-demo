import os
import sys
import asyncio
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools.bigquery import BigQueryCredentialsConfig
from google.adk.tools.bigquery import BigQueryToolset
from google.adk.tools.bigquery.config import BigQueryToolConfig
from google.adk.tools.bigquery.config import WriteMode
from google.genai import types
import google.auth

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, project_root)

from utils.file_loader import load_file

# Load environment variables from project root
load_dotenv(os.path.join(project_root, ".env"))

# Get project ID from environment variable
project_id = os.getenv("GCP_PROJECT_ID")

# Define a tool configuration to block any write operations
tool_config = BigQueryToolConfig(
    write_mode=WriteMode.BLOCKED,
    compute_project_id=project_id
)

application_default_credentials, _ = google.auth.default()
credentials_config = BigQueryCredentialsConfig(
    credentials=application_default_credentials
)

bigquery_toolset = BigQueryToolset(
    credentials_config=credentials_config,
    bigquery_tool_config=tool_config
)

# Get the agent directory for loading files
agent_dir = os.path.dirname(__file__)

root_agent = Agent(
    model='gemini-2.5-flash',
    name='kyc_agent',
    description=load_file(os.path.join(agent_dir, 'description.txt')),
    instruction=load_file(os.path.join(agent_dir, 'instruction.txt')),
    tools=[bigquery_toolset],
)



# Optional: Helper function for standalone testing
def call_agent(query):
    """
    Helper function to call the agent with a query in standalone mode.
    Only used when running the module directly (not via ADK dev server).
    """
    # Define constants for the application
    APP_NAME = "fraud_detection_kyc_app"
    USER_ID = "kyc_analyst_user"
    SESSION_ID = "kyc_session_1"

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
    call_agent("show me the high-risk customers with PEP flags")