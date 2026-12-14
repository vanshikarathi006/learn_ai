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
prompt = "Do you know about python?"
message = {
    "role": role, 
    "content": prompt
}
messages = [message]  # Create a list of messages to send to the API
response = client.chat.completions.create(model=model, messages=messages)  # Send the chat request to the Groq API
print(response)  # Print the response content from the API