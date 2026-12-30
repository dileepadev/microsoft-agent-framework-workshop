"""
OpsAgent as a Foundry Hosted Agent.

Foundry talks to an agent through its Responses protocol on port 8088, not
through our HTTP API. `ResponsesHostServer` speaks that protocol, and the agent
is the same one. `python deploy/build.py foundry-hosted-agent` puts it here.
"""

import os

from agent_framework.foundry import FoundryChatClient, ResponsesHostServer
from azure.identity import DefaultAzureCredential

from agent import create_ops_agent
from providers import create_chat_client


def create_client():
    # Set LLM_PROVIDER to use any provider in app/providers.py. Without it, use
    # the project the agent runs in, where Foundry supplies the endpoint and the
    # agent signs in as itself.
    if os.getenv("LLM_PROVIDER"):
        return create_chat_client()
    return FoundryChatClient(
        project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        model=os.environ["AZURE_AI_MODEL_DEPLOYMENT_NAME"],
        credential=DefaultAzureCredential(),
    )


if __name__ == "__main__":
    # Foundry keeps the conversation, so the agent must not keep its own.
    ResponsesHostServer(create_ops_agent(client=create_client(), with_memory=False)).run()
