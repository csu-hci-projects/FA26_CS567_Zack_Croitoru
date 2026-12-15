from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

response = client.responses.create(
    model="gpt-6-luna",
    input="Hello! I'm testing my first OpenAI API request. Please introduce yourself in one sentence."
)

print(response.output_text)
