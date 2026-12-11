import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.retrievers import BM25Retriever
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

# Load all 5 PDF files from folder
pdf_folder = r"D:\Python\college_notes_pdfs"
documents = []

for file in sorted(os.listdir(pdf_folder)):
    if file.endswith(".pdf"):
        loader = PyPDFLoader(os.path.join(pdf_folder, file))
        documents.extend(loader.load())

# Initialize embeddings
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

# Vector database
vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embeddings
)

# Semantic retriever
vector_retriever = vectorstore.as_retriever(
    search_kwargs={"k": 3}
)

# Keyword retriever
bm25_retriever = BM25Retriever.from_documents(
    documents
)
bm25_retriever.k = 3

query = "functions"

# Retrieve results
vector_results = vector_retriever.invoke(query)
bm25_results = bm25_retriever.invoke(query)

print("\nVECTOR SEARCH RESULTS")
for doc in vector_results:
    print(f"[{os.path.basename(doc.metadata['source'])}]\n{doc.page_content}\n")

print("\nBM25 SEARCH RESULTS")
for doc in bm25_results:
    print(f"[{os.path.basename(doc.metadata['source'])}]\n{doc.page_content}\n")
