import os
import re
import uuid
import shutil
from datetime import datetime, timezone

import uvicorn
import ollama
import chromadb
from pypdf import PdfReader
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel


# ==========================================
# 1. INITIALIZE FASTAPI
# ==========================================

app = FastAPI(
    title="HR Policy Multi-Query Retriever API",
    description="Multi-Query RAG API using FastAPI, Ollama (llama3.2 + nomic-embed-text), and ChromaDB",
    version="1.0.0",
)


# ==========================================
# 2. CONFIGURATION & CHROMADB
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LLM_MODEL = "llama3.2:latest"
EMBED_MODEL = "nomic-embed-text"

client = chromadb.PersistentClient(
    path=os.path.join(BASE_DIR, "chroma_multi_query_db")
)
collection = client.get_or_create_collection(name="hr_policy_docs")

# Stores history for GET /retrieval-history
retrieval_history = []


# ==========================================
# 3. PDF EXTRACTION & CHUNKING
# ==========================================

def extract_text(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


def create_chunks(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk.strip())
        start += chunk_size - overlap
    return chunks


# ==========================================
# 4. OLLAMA EMBEDDINGS & INGESTION
# ==========================================

def generate_embeddings(texts: list[str]) -> list[list[float]]:
    response = ollama.embed(model=EMBED_MODEL, input=texts)
    return response["embeddings"]


def ingest_pdf(pdf_path: str, filename: str) -> int:
    text = extract_text(pdf_path)
    if not text.strip():
        raise ValueError("No extractable text found in PDF.")

    chunks = create_chunks(text)
    if not chunks:
        raise ValueError("No text chunks created.")

    embeddings = generate_embeddings(chunks)
    ids = [str(uuid.uuid4()) for _ in chunks]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=[{"source": filename, "chunk": i} for i in range(len(chunks))],
    )
    return len(chunks)


# ==========================================
# 5. MULTI-QUERY GENERATION & RETRIEVAL
# ==========================================

def generate_alternative_queries(question: str, num_queries: int = 3) -> list[str]:
    prompt = f"""You are an AI assistant helping an HR knowledge retrieval system.
Generate exactly {num_queries} different alternative ways to ask the following employee question so that a vector search can find all relevant HR policy sections.
Return ONLY the {num_queries} questions, one per line, without numbering, bullets, or extra commentary.

Original Question: {question}
"""
    response = ollama.chat(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0.3},
    )

    raw_lines = response["message"]["content"].strip().splitlines()
    cleaned = []
    for line in raw_lines:
        line = re.sub(r"^\s*(?:\d+[\.\)]\s*|[-*•]\s*)", "", line).strip()
        if line and line.lower() != question.strip().lower():
            cleaned.append(line)
        if len(cleaned) == num_queries:
            break

    return cleaned


def multi_query_retrieve(question: str, top_k: int = 3) -> dict:
    if collection.count() == 0:
        raise ValueError("No HR policy PDFs uploaded yet. Please call POST /upload first.")

    alternative_queries = generate_alternative_queries(question, num_queries=3)
    all_queries = [question] + alternative_queries

    query_embeddings = generate_embeddings(all_queries)

    unique_chunks = []
    seen_texts = set()
    total_raw_hits = 0

    for emb in query_embeddings:
        results = collection.query(
            query_embeddings=[emb],
            n_results=min(top_k, collection.count()),
        )
        docs = results["documents"][0]
        metas = results["metadatas"][0]
        total_raw_hits += len(docs)

        for doc_text, meta in zip(docs, metas):
            if doc_text not in seen_texts:
                seen_texts.add(doc_text)
                unique_chunks.append({
                    "content": doc_text,
                    "source": meta.get("source", "unknown.pdf"),
                    "chunk": meta.get("chunk", 0),
                })

    return {
        "alternative_queries": alternative_queries,
        "all_queries": all_queries,
        "total_raw_hits": total_raw_hits,
        "unique_chunks": unique_chunks,
    }


def generate_answer(question: str, chunks: list[dict]) -> str:
    context = "\n\n".join(
        f"[{c['source']} | chunk {c['chunk']}] {c['content']}" for c in chunks
    )

    prompt = f"""You are an HR Policy Assistant.
Answer the employee's question using ONLY the provided HR policy context.
If the answer is not in the context, say "Information not found in the uploaded HR policy documents."

Context:
{context}

Question:
{question}

Answer:"""

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0},
    )
    return response["message"]["content"].strip()


# ==========================================
# 6. PYDANTIC MODELS & ENDPOINTS
# ==========================================

class MultiQueryRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {
        "message": "HR Policy Multi-Query Retriever API",
        "embedding_model": EMBED_MODEL,
        "llm_model": LLM_MODEL,
        "total_indexed_chunks": collection.count(),
        "endpoints": ["POST /upload", "POST /multi-query", "GET /retrieval-history"],
    }


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    temp_path = os.path.join(BASE_DIR, f"temp_{uuid.uuid4()}.pdf")
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        chunks_created = ingest_pdf(temp_path, file.filename)
        return {
            "message": "HR policy PDF uploaded and indexed successfully.",
            "filename": file.filename,
            "chunks_created": chunks_created,
            "embedding_model": EMBED_MODEL,
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await file.close()
        if os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/multi-query")
def multi_query_search(request: MultiQueryRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        retrieval = multi_query_retrieve(request.question)
        answer = generate_answer(request.question, retrieval["unique_chunks"])

        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "question": request.question,
            "alternative_queries": retrieval["alternative_queries"],
            "queries_executed": retrieval["all_queries"],
            "total_raw_hits": retrieval["total_raw_hits"],
            "unique_chunks_count": len(retrieval["unique_chunks"]),
            "retrieved_chunks": retrieval["unique_chunks"],
            "answer": answer,
        }
        retrieval_history.append(record)
        return record

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/retrieval-history")
def get_retrieval_history():
    return {
        "total_queries": len(retrieval_history),
        "history": retrieval_history,
    }


if __name__ == "__main__":
    uvicorn.run("Multi_Query_FastAPI:app", host="127.0.0.1", port=8000, reload=True)
