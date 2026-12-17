import fastapi
import os
from pydantic import BaseModel
from google import genai
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
import time
import fitz
from fastapi import UploadFile, File, HTTPException

app = fastapi.FastAPI()

#allows frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
myModel = os.getenv("MODEL")

client = genai.Client(api_key=api_key)
 
#so like this is a class for what we gettin from react
#we get the JSON format of the question from REACT, 
#we gonna convert it into a python object we can use in our backend
class QuestionRequest(BaseModel):
    question: str

#okay! first real endpoint. receives question and asks the api, 
#prompting a response

#dont worry ts js for timing reasons, tracking how long the bot is taking to see if it can be shortened or wtv
start = time.perf_counter()
@app.post("/ask")
async def ask_question(request: QuestionRequest):
    response = client.models.generate_content(
        model=myModel,
        contents=request.question
    )

    print(response.text)
    end = time.perf_counter()

    print(f"Gemini response time: {end - start:.2f} seconds")

    return {"answer": response.text}

#okay, next endpoint. now we're taking PDF documents as well as questions

