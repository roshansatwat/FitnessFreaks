import openai 
import time
import os 
from dotenv import load_dotenv

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")
openai.assisstant_id = os.getenv("OPENAI_ASSISTANT_ID")

def call_openai(prompt):
    if not openai.api_key:
        raise Exception("OpenAI API Key is not set in environment variables.")
    if not openai.assisstant_id:
        raise Exception("OpenAI Assistant ID is not set in environment variables.")

    try:
        # Step 1: Create a new thread
        thread = openai.beta.threads.create()

        # Step 2: Post user's prompt to the thread
        openai.beta.threads.messages.create(
            thread_id=thread.id,
            role="user",
            content=prompt
        )

        # Step 3: Run the assistant
        run = openai.beta.threads.runs.create(
            thread_id=thread.id,
            assistant_id=openai.assisstant_id,
        )

        # Step 4: Poll for completion
        while True:
            status = openai.beta.threads.runs.retrieve(
                thread_id=thread.id,
                run_id=run.id
            )
            if status.status == "completed":
                break
            elif status.status in ["failed", "cancelled", "expired"]:
                raise Exception(f"Run failed with status: {status.status}")
            time.sleep(1)  # Avoid spamming the API

        # Step 5: Fetch the response
        messages = openai.beta.threads.messages.list(thread_id=thread.id)
        for message in reversed(messages.data):
            if message.role == "assistant":
                return message.content[0].text.value

        raise Exception("No response from assistant.")

    except Exception as e:
        return f"Error: {str(e)}"
