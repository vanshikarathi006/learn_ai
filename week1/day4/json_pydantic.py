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
from pydantic import BaseModel

class Ticket(BaseModel):
    name: str
    email: str
    issue: str
schema = Ticket.model_json_schema()  # Generate the JSON schema for the Ticket model
response_format = {
    "type": "json_object"
}
system_prompt = f""" Extract the personal information from the ticket strictly based on this schema and give me the result in JSON format: {schema} """
message_system = {
    "role": "system", 
    "content": system_prompt
}
text = "Hello my name is vanshika.I have an iphone which is not working at all. My address is delhi. My email is abc@gmail.com . My contact number is 234667"
prompt = f"""This is a customer ticket . Please extract the personal information from this {text} """
message = {
    "role": role, 
    "content": prompt
}
messages = [message_system, message]  # Create a list of messages to send to the API
response = client.chat.completions.create(model=model, messages=messages,temperature = 1, response_format = response_format)  # Send the chat request to the Groq API
answer = response.choices[0].message.content  # Extract the content of the first message in the response
print(answer)  # Print the response content from the API

# reading json file
import json
raw_json = answer
data_file = json.loads(raw_json) # parse the JSON string into a Python dictionary
ticket = Ticket(**data_file)  # Create a Ticket instance from the parsed JSON data
print(ticket.name)
print(ticket.email)
print(ticket.issue)