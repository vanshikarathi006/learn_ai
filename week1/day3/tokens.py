import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
load_dotenv()  # Load environment variables from .env file
my_api_key = os.getenv("GROQ_API_KEY")  # Retrieve the API key from environment variables
if not my_api_key:
    raise ValueError("API key environment variable is not set.")
client = Groq(api_key=my_api_key)  # Initialize the Groq client with the API key
model = "openai/gpt-oss-20b"
role = "user"
prompt1 = "Hi!"
prompt2 = "Explain time travel in breif"
prompts = [prompt1, prompt2]  # Create a list of prompts to send to the API
for prompt in prompts:
    message = {
    "role": role, 
    "content": prompt
    }
    messages = [message]  # Create a list of messages to send to the API
    response = client.chat.completions.create(model=model, messages=messages, max_tokens=100)  # Send the chat request to the Groq API
    usage = response.usage  # Get the usage information from the response
    print(f"Prompt: {prompt} --> Your token :{usage.prompt_tokens} Completion tokens : {usage.completion_tokens} Total tokens : {usage.total_tokens} Finish Reason: {response.choices[0].finish_reason}")  # Print the response content from the API
