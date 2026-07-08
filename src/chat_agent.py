import os
from dotenv import load_dotenv
from openai import RateLimitError
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
import time

load_dotenv()

endpoint = os.getenv("AZURE_ENDPOINT")
agent_name = os.getenv("AZURE_AGENT_NAME")

if not endpoint or not agent_name:
    raise ValueError("Set AZURE_ENDPOINT and AZURE_AGENT_NAME in your .env file")

project_client = AIProjectClient(
    endpoint=endpoint,
    credential=DefaultAzureCredential(),
    allow_preview=True,
)

import time

with project_client:
    openai_client = project_client.get_openai_client(agent_name=agent_name)

    for attempt in range(5):  # up to 5 retries
        try:
            response = openai_client.responses.create(
                model="Phi-4",
                input="Hello, what can you help me with?",
            )

            # If the service returned an error payload
            if hasattr(response, "error") and response.error:
                if response.error.code == "rate_limit_exceeded":
                    print("Rate limit hit, retrying...")
                    time.sleep(2 ** attempt)  # exponential backoff
                    continue
                else:
                    print("Error:", response.error)
                    break

            # Otherwise, print the agent’s reply
            print(f"Response: {response.output_text}")
            break

        except Exception as e:
            print("Exception:", e)
            time.sleep(2 ** attempt)
