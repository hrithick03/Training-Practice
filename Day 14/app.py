import os
import uuid
import requests
import gradio as gr
import ollama
import chromadb

from pypdf import PdfReader


# =====================================================
# 1. STUDENT MARKS - SIMPLE PYTHON DICTIONARY
# =====================================================

STUDENTS = {
    "rahul": {"RAG": 4, "FastAPI": 8, "Agents": 5},
    "priya": {"RAG": 9, "FastAPI": 8, "Agents": 9},
    "john": {"RAG": 5, "FastAPI": 4, "Agents": 6},
    "david": {"RAG": 8, "FastAPI": 9, "Agents": 7}
}


def get_student_scores(name):
    """Get student marks and identify topics below 6/10."""
    marks = STUDENTS.get(name.lower().strip())

    if not marks:
        return {"error": "Student not found"}

    weak_topics = [
        topic for topic, score in marks.items()
        if score < 6
    ]

    return {
        "student": name,
        "marks": marks,
        "weak_topics": weak_topics
    }


def get_students_below_six():
    """Find students with at least one topic below 6/10 along with their marks and weak topics."""
    result = []

    for name, marks in STUDENTS.items():
        weak_topics = [topic for topic, score in marks.items() if score < 6]
        if weak_topics:
            result.append({
                "student": name.title(),
                "marks": marks,
                "weak_topics": weak_topics
            })

    return result


# =====================================================
# 2. CHROMADB - PDF INGESTION AND RAG SEARCH
# =====================================================

chroma = chromadb.PersistentClient(path="./chroma_db")

collection = chroma.get_or_create_collection(
    name="course_materials"
)


def split_text(text, chunk_size=700, overlap=100):
    chunks = []
    start = 0

    while start < len(text):
        chunk = text[start:start + chunk_size].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def upload_pdfs(files):
    if not files:
        return "Please upload PDF files."

    total = 0

    for file_path in files:
        filename = os.path.basename(file_path)
        reader = PdfReader(file_path)

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            for chunk_idx, chunk in enumerate(split_text(text)):
                embedding = ollama.embeddings(
                    model="nomic-embed-text",
                    prompt=chunk
                )["embedding"]

                collection.upsert(
                    ids=[f"{filename}_p{page_number}_c{chunk_idx}"],
                    documents=[chunk],
                    embeddings=[embedding],
                    metadatas=[{
                        "source": filename,
                        "page": page_number
                    }]
                )

                total += 1

    return f"Successfully indexed {total} chunks."


def search_course_material(query):
    """Search uploaded PDF content using ChromaDB."""

    if not query or not query.strip() or query.strip() == "*":
        return {"error": "Provide a specific topic query (e.g., 'RAG' or 'FastAPI'), not '*'."}

    if collection.count() == 0:
        return {"message": "No PDFs uploaded. Please upload course notes first."}

    embedding = ollama.embeddings(
        model="nomic-embed-text",
        prompt=query
    )["embedding"]

    result = collection.query(
        query_embeddings=[embedding],
        n_results=min(6, collection.count())
    )

    output = []
    seen = set()

    for doc, meta in zip(
        result["documents"][0],
        result["metadatas"][0]
    ):
        key = (meta["source"], meta["page"], doc)
        if key not in seen:
            seen.add(key)
            output.append({
                "content": doc,
                "source": meta["source"],
                "page": meta["page"]
            })
        if len(output) == 3:
            break

    return output


# =====================================================
# 3. FASTAPI DOMAIN API TOOL
# =====================================================

API_URL = "http://127.0.0.1:8000"


def get_revision_modules(topic):
    """Get revision modules from the FastAPI course API."""

    try:
        response = requests.get(
            f"{API_URL}/modules/{topic}",
            timeout=10
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as e:
        return {"error": f"Course API unavailable: {e}"}


# =====================================================
# 4. TOOL DEFINITIONS
# =====================================================

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_student_scores",
            "description": "Get a student's marks and identify weak topics below 6 out of 10.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"}
                },
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_course_material",
            "description": "Search uploaded course PDFs for learning content about a topic.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_revision_modules",
            "description": "Get revision modules and practice exercises from the course API.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string"}
                },
                "required": ["topic"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_students_below_six",
            "description": "List students who have at least one topic score below 6 out of 10.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]


# =====================================================
# 5. TOOL EXECUTION
# =====================================================

def execute_tool(name, args):

    if name == "get_student_scores":
        return get_student_scores(args["name"])

    elif name == "search_course_material":
        return search_course_material(args["query"])

    elif name == "get_revision_modules":
        return get_revision_modules(args["topic"])

    elif name == "get_students_below_six":
        return get_students_below_six()

    return "Tool not found"


# =====================================================
# 6. REACT-STYLE AGENT
# =====================================================

def run_agent(question):

    messages = [
        {
            "role": "system",
            "content": """
You are a Student Learning Assistant.

You have four tools:
1. get_student_scores(name): Get a specific student's marks and weak topics (< 6/10).
2. get_students_below_six(): List all students who have at least one topic below 6/10.
3. search_course_material(query): Search uploaded course PDFs for a specific topic (never pass '*').
4. get_revision_modules(topic): Get revision modules from the course API for a specific topic.

Rules:
- Student marks and grades come ONLY from get_student_scores or get_students_below_six. Never invent grades from PDF content.
- If the user asks about students or weak topics without naming a student, call get_students_below_six first, then get_student_scores for each student.
- For a student revision plan:
  1. Retrieve the student's marks.
  2. Identify every topic strictly below 6/10 (do not treat scores >= 6 as weak).
  3. Call search_course_material with each weak topic name.
  4. Call get_revision_modules with each weak topic name.
- Use actual tool results only. If a tool fails, clearly mention it.
- Do not reveal hidden internal reasoning.
"""
        },
        {
            "role": "user",
            "content": question
        }
    ]

    logs = []

    for step in range(10):

        response = ollama.chat(
            model="llama3.2:latest",
            messages=messages,
            tools=tools,
            options={"temperature": 0}
        )

        message = response["message"]
        messages.append(message)

        tool_calls = message.get("tool_calls")

        if not tool_calls:
            return message["content"], logs

        for call in tool_calls:

            name = call["function"]["name"]
            args = call["function"]["arguments"]

            logs.append(f"Calling tool: {name}")
            logs.append(f"Arguments: {args}")

            try:
                result = execute_tool(name, args)
            except Exception as e:
                result = {"error": str(e)}

            logs.append(f"Observation: {result}")

            messages.append({
                "role": "tool",
                "content": str(result)
            })

    return "Maximum tool steps reached.", logs


# =====================================================
# 7. GRADIO INTERFACE
# =====================================================

def ask_agent(question):

    if not question.strip():
        return "Please enter a question.", ""

    try:
        answer, logs = run_agent(question)

        return answer, "\n\n".join(logs)

    except Exception as e:
        return f"Error: {e}", "Check Ollama and the model."


with gr.Blocks(title="Student Learning Assistant") as app:

    gr.Markdown("# Student Learning Assistant")
    gr.Markdown("Agentic RAG using Ollama, ChromaDB and FastAPI")

    with gr.Tab("Upload PDFs"):

        files = gr.File(
            file_count="multiple",
            file_types=[".pdf"],
            type="filepath"
        )

        upload_button = gr.Button("Upload and Index")

        upload_result = gr.Textbox(label="Upload Status")

        upload_button.click(
            upload_pdfs,
            inputs=files,
            outputs=upload_result
        )

    with gr.Tab("Ask Agent"):

        question = gr.Textbox(
            label="Enter your question",
            placeholder="Generate a revision plan for Rahul"
        )

        ask_button = gr.Button("Ask Agent")

        answer = gr.Textbox(
            label="Revision Report",
            lines=15
        )

        tool_log = gr.Textbox(
            label="Tool Calls and Observations",
            lines=15
        )

        ask_button.click(
            ask_agent,
            inputs=question,
            outputs=[answer, tool_log]
        )

    gr.Markdown("""
### Try these questions
- Generate a revision plan for Rahul.
- Show John's marks.
- List all students scoring below 6.
- Explain RAG using my uploaded notes.
""")

if __name__ == "__main__":
    app.launch()
