import os
import time

from dotenv import load_dotenv
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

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


def send_message(openai_client, user_input, max_retries=5):
    for attempt in range(max_retries):
        try:
            response = openai_client.responses.create(
                model="Phi-4",
                input=user_input,
            )
            return response.output_text
        except Exception as e:
            print(f"Error on attempt {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                raise RuntimeError("Max retries exceeded") from e


def chat_loop():
    with project_client:
        openai_client = project_client.get_openai_client(agent_name=agent_name)
        print("💬 Multi-turn chat started. Type 'exit' to quit.")
        while True:
            user_input = input("You: ")
            if user_input.lower() in ["exit", "quit"]:
                print("Chat ended.")
                break
            reply = send_message(openai_client, user_input)
            print("Agent:", reply)


if __name__ == "__main__":
    chat_loop()
