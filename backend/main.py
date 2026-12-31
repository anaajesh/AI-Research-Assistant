import fastapi
import os
from pydantic import BaseModel
from google import genai
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
import time
import fitz
from fastapi import UploadFile, File, HTTPException
from google.genai import types
import psycopg
from pgvector.psycopg import register_vector

app = fastapi.FastAPI()

#allows frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#gemini api key and model
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
myModel = os.getenv("MODEL")
embedding_model = os.getenv("EMBEDDING_MODEL")
database_url = os.getenv("DATABASE_URL")

client = genai.Client(api_key=api_key)
 
def generate_embeddings(texts, task_type):
    result = client.models.embed_content(
        model=embedding_model,
        contents=texts,
        config=types.EmbedContentConfig(
            task_type=task_type
        )
    )

    return [embedding.values for embedding in result.embeddings]

def generate_embedding(text, task_type):
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type
        )
    )

    return result.embeddings[0].values

def get_db_connection():
    conn = psycopg.connect(database_url)
    register_vector(conn)
    return conn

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

#chunking time! as we ingest the pdf, we gotta chunk ts
def chunk_text(text, chunk_size=1000, overlap=200):
    chunks = []

    start = 0

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


#okay, next endpoint. now we're taking PDF documents as well as questions

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    pdf_bytes = await file.read()

    document = fitz.open(
        stream=pdf_bytes,
        filetype="pdf"
    )

    pages = []

    for page_number, page in enumerate(document):
        text = page.get_text()

        pages.append({
            "page_number": page_number + 1,
            "text": text
        })


    chunks = []

    for page in pages:
        page_chunks = chunk_text(page["text"])

        for chunk_index, chunk in enumerate(page_chunks):
            chunks.append({
                "page_number": page["page_number"],
                "chunk_index": chunk_index,
                "text": chunk
            })

    # Generate embeddings for all document chunks

    chunk_texts = [chunk["text"] for chunk in chunks]

    if chunk_texts:
        embeddings = generate_embeddings(
            chunk_texts,
            "RETRIEVAL_DOCUMENT"
        )

        for chunk, embedding in zip(chunks, embeddings):
            chunk["embedding"] = embedding

    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO documents (filename)
            VALUES (%s)
            RETURNING id;
            """,
            (file.filename,)
        )

        document_id = cursor.fetchone()[0]

        print(f"Saved document with ID: {document_id}")

        for chunk in chunks:
            cursor.execute(
                """
                INSERT INTO chunks (
                    document_id,
                    page_number,
                    chunk_index,
                    content,
                    embedding
                )
                VALUES (%s, %s, %s, %s, %s);
                """,
                (
                    document_id,
                    chunk["page_number"],
                    chunk["chunk_index"],
                    chunk["text"],
                    chunk["embedding"]
                )
            )

        conn.commit()

        print(f"Successfully saved {len(chunks)} chunks!")

    except Exception as e:
        conn.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )

    finally:
        conn.close()

    if chunks:
        print(f"Successfully embedded {len(chunks)} chunks!")
        print(f"Embedding dimensions: {len(chunks[0]['embedding'])}")
        print(f"First embedding preview: {chunks[0]['embedding'][:5]}")


    document.close()

    return {
        "filename": file.filename,
        "page_count": len(pages),
        "pages": pages,
        "chunks": [
            {
                "page_number": chunk["page_number"],
                "chunk_index": chunk["chunk_index"],
                "text": chunk["text"]
            }
            for chunk in chunks
        ],
        "chunk_count": len(chunks),
        "embedding_dimensions": len(chunks[0]["embedding"]) if chunks else 0
    }
