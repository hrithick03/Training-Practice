import os
import uuid
import shutil

import uvicorn

import gradio as gr
import ollama
import chromadb

from pypdf import PdfReader

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException
)

from pydantic import BaseModel


# ==========================================
# 1. INITIALIZE FASTAPI
# ==========================================

app = FastAPI(
    title="FastAPI RAG Application",
    description="RAG using Ollama, Nomic and ChromaDB",
    version="1.0"
)


# ==========================================
# 2. OLLAMA MODELS
# ==========================================

LLM_MODEL = "llama3.2:latest "
EMBED_MODEL = "nomic-embed-text"


# ==========================================
# 3. INITIALIZE CHROMADB
# ==========================================

client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = client.get_or_create_collection(
    name="documents_nomic"
)


# ==========================================
# 4. PDF TEXT EXTRACTION
# ==========================================

def extract_text(pdf_path):

    reader = PdfReader(pdf_path)

    text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


# ==========================================
# 5. TEXT CHUNKING
# ==========================================

def create_chunks(text, chunk_size=500, overlap=100):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# ==========================================
# 6. GENERATE NOM​IC EMBEDDINGS
# ==========================================

def generate_embeddings(texts):

    response = ollama.embed(
        model=EMBED_MODEL,
        input=texts
    )

    return response["embeddings"]


# ==========================================
# 7. INGEST PDF INTO CHROMADB
# ==========================================

def ingest_pdf(pdf_path):

    text = extract_text(pdf_path)

    if not text.strip():

        raise ValueError(
            "No extractable text found in PDF."
        )

    chunks = create_chunks(text)

    if not chunks:
        raise ValueError("No text chunks created.")

    embeddings = generate_embeddings(chunks)

    ids = [
        str(uuid.uuid4())
        for _ in chunks
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=[
            {
                "source": os.path.basename(pdf_path),
                "chunk": i
            }
            for i in range(len(chunks))
        ]
    )

    return len(chunks)


# ==========================================
# 8. RETRIEVE RELEVANT DOCUMENTS
# ==========================================

def retrieve_documents(question):

    if collection.count() == 0:

        raise ValueError(
            "Please upload a PDF first."
        )

    query_embedding = generate_embeddings(
        [question]
    )[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(3, collection.count())
    )

    documents = results["documents"][0]

    return documents


# ==========================================
# 9. GENERATE ANSWER USING OLLAMA
# ==========================================

def generate_answer(question):

    documents = retrieve_documents(question)

    context = "\n\n".join(documents)

    prompt = f"""
You are an employee knowledge assistant.

Answer the question using only the provided context.

If the answer is not available,
say "Information not found in documents."

Context:
{context}

Question:
{question}

Answer:
"""

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]


# ==========================================
# 10. PYDANTIC REQUEST MODEL
# ==========================================

class QuestionRequest(BaseModel):

    question: str


# ==========================================
# 11. FASTAPI HOME ENDPOINT
# ==========================================

@app.get("/")

def home():

    return {
        "message": "Welcome to FastAPI RAG Application",
        "embedding_model": EMBED_MODEL,
        "llm_model": LLM_MODEL
    }


# ==========================================
# 12. FASTAPI UPLOAD ENDPOINT
# ==========================================

@app.post("/upload")

async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    temp_path = f"temp_{uuid.uuid4()}.pdf"

    try:

        with open(temp_path, "wb") as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )

        count = ingest_pdf(temp_path)

        return {
            "message": "PDF uploaded successfully",
            "chunks_created": count,
            "embedding_model": EMBED_MODEL
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:

        await file.close()

        if os.path.exists(temp_path):
            os.remove(temp_path)


# ==========================================
# 13. FASTAPI ASK ENDPOINT
# ==========================================

@app.post("/ask")

def ask_question(request: QuestionRequest):

    try:

        answer = generate_answer(
            request.question
        )

        return {
            "question": request.question,
            "answer": answer
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 14. GRADIO PDF UPLOAD FUNCTION
# ==========================================

def gradio_upload(file):

    if file is None:

        return "Please upload a PDF."

    try:

        count = ingest_pdf(file)

        return (
            "PDF processed successfully!\n"
            f"Chunks created: {count}\n"
            f"Embedding model: {EMBED_MODEL}"
        )

    except Exception as e:

        return f"Error: {str(e)}"


# ==========================================
# 15. GRADIO QUESTION FUNCTION
# ==========================================

def gradio_ask(question):

    if not question or not question.strip():

        return "Please enter a question."

    try:

        answer = generate_answer(question)

        return answer

    except Exception as e:

        return f"Error: {str(e)}"


# ==========================================
# 16. GRADIO USER INTERFACE
# ==========================================

with gr.Blocks(
    title="Employee Knowledge Assistant"
) as demo:

    gr.Markdown(
        "# Employee Knowledge Assistant"
    )

    gr.Markdown(
        "Upload PDF documents and ask questions using RAG."
    )

    # PDF Upload Tab
    with gr.Tab("Upload Documents"):

        pdf_file = gr.File(
            label="Upload PDF",
            file_types=[".pdf"],
            type="filepath"
        )

        upload_button = gr.Button(
            "Process PDF",
            variant="primary"
        )

        upload_output = gr.Textbox(
            label="Upload Status",
            lines=3
        )

        upload_button.click(
            fn=gradio_upload,
            inputs=pdf_file,
            outputs=upload_output
        )

    # Question Answering Tab
    with gr.Tab("Ask Questions"):

        question = gr.Textbox(
            label="Enter your question",
            placeholder="What is the annual leave policy?"
        )

        ask_button = gr.Button(
            "Ask Question",
            variant="primary"
        )

        answer = gr.Textbox(
            label="AI Answer",
            lines=8
        )

        ask_button.click(
            fn=gradio_ask,
            inputs=question,
            outputs=answer
        )


# ==========================================
# 17. MOUNT GRADIO INTO FASTAPI
# ==========================================

app = gr.mount_gradio_app(
    app,
    demo,
    path="/gradio"
)
if __name__ == "__main__":
    uvicorn.run("Rag_Fastapi:app", host="127.0.0.1", port=8000, reload=True)