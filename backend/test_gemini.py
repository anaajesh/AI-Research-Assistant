
import os
from dotenv import load_dotenv
from google import genai

#parses env file and load all the environment variables
load_dotenv()

#get api key from env and the model
api_key = os.getenv("GEMINI_API_KEY")
myModel = os.getenv("MODEL")

#initialize client
client = genai.Client(api_key=api_key)

#response h-> generate_content prompts ai response
response = client.models.generate_content(
    model= myModel,
    contents="Explain what an API is in simple terms."
)

print(response.text)
