from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate

# 1. Sample documents with source metadata
documents = [
    Document(
        page_content="Monday: Mathematics class starts at 9:00 AM and ends at 10:00 AM.",
        metadata={"source": "school_timetable.pdf", "page": 1}
    ),
    Document(
        page_content="Monday: English class starts at 10:00 AM and ends at 11:00 AM.",
        metadata={"source": "school_timetable.pdf", "page": 1}
    ),
    Document(
        page_content="Monday: Science class starts at 11:15 AM and ends at 12:15 PM.",
        metadata={"source": "school_timetable.pdf", "page": 1}
    ),
    Document(
        page_content="Tuesday: Mathematics class starts at 10:00 AM and ends at 11:00 AM.",
        metadata={"source": "school_timetable.pdf", "page": 2}
    ),
    Document(
        page_content="Tuesday: Computer Science class starts at 1:00 PM and ends at 2:00 PM.",
        metadata={"source": "school_timetable.pdf", "page": 2}
    ),
    Document(
        page_content="Wednesday: Mathematics class starts at 8:30 AM and ends at 9:30 AM.",
        metadata={"source": "school_timetable.pdf", "page": 3}
    )
]

# 2. Embedding model
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

# 3. Create vector database
vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embeddings
)

# 4. Create retriever
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 3}
)

# 5. Initialize LLM
llm = ChatOllama(
    model="llama3.2:latest",
    temperature=0
)

# 6. User question
query = "When does the mathematics class start on Monday?"

# 7. Retrieve relevant documents
results = retriever.invoke(query)

print("\nRETRIEVED DOCUMENTS")

# 8. Prepare context with citations
context = ""

for i, doc in enumerate(results, start=1):

    source = doc.metadata["source"]
    page = doc.metadata["page"]

    context += f"""
    [{i}]
    Content: {doc.page_content}
    Source: {source}
    Page: {page}
    """

    print(f"\n[{i}] {doc.page_content}")
    print(f"Source: {source}, Page: {page}")

# 9. Grounded prompt
prompt = ChatPromptTemplate.from_template("""
You are a helpful School Timetable Assistant.

Answer the question using ONLY the
provided context.

Rules:
1. Do not use outside knowledge.
2. Do not invent information.
3. Include citations like [1], [2].
4. Mention the source filename and page number.
5. If the answer is unavailable, say:
   "Information not found in the timetable."

Context:
{context}

Question:
{question}

Answer with citations:
""")

# 10. Generate grounded answer
chain = prompt | llm

response = chain.invoke({
    "context": context,
    "question": query
})

print("\nGROUNDED ANSWER")
print(response.content)
