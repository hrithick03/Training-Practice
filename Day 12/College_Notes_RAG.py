import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate

# 1. Load Python notes PDFs with source filename and page number metadata
pdf_folder = r"D:\Python\college_notes_pdfs"
documents = []

for file in sorted(os.listdir(pdf_folder)):
    if file.endswith(".pdf"):
        loader = PyPDFLoader(os.path.join(pdf_folder, file))
        documents.extend(loader.load())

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

# 6. Student question
query = "What is a Python function?"

# 7. Retrieve relevant PDF pages
results = retriever.invoke(query)

print("\nRETRIEVED DOCUMENTS")

# 8. Prepare context with PDF filename and page number citations
context = ""
citations = []

for i, doc in enumerate(results, start=1):
    source = os.path.basename(doc.metadata.get("source", "unknown.pdf"))
    page = doc.metadata.get("page", 0) + 1  # PyPDFLoader pages are 0-indexed

    context += f"""
    [{i}]
    Content: {doc.page_content}
    PDF Filename: {source}
    Page Number: {page}
    """

    citations.append(f"[{i}] {source} (Page {page})")
    print(f"\n[{i}] {doc.page_content}")
    print(f"Citation: {source}, Page {page}")

# 9. Grounded prompt
prompt = ChatPromptTemplate.from_template("""
You are a helpful RAG assistant for college Python notes.

Answer the question using ONLY the provided context.

Rules:
1. Do not use outside knowledge.
2. Do not invent information.
3. Include citations with the PDF filename and page number, e.g. [1] (filename.pdf, Page 1).
4. Use only the available source references.
5. If the answer is unavailable, say:
   "Information not found in the documents."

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

print("\nCITATIONS")
for citation in citations:
    print(citation)
