import fastapi
from google import genai

app = fastapi.FastAPI()

@app.get("/")
def home():
    return("default endpoint")

@app.get("/health")
def health():
    return("health check")