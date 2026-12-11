from langchain_core.documents import Document
from langchain_community.retrievers import BM25Retriever
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

# 5 College Python Notes PDFs
documents = [
    Document(page_content="PDF 1: Python basics cover variables, data types, lists, and dictionaries."),
    Document(page_content="PDF 2: Python functions are defined using the def keyword and return values."),
    Document(page_content="PDF 3: Reusable code blocks use def, parameters, lambda, and return statements."),
    Document(page_content="PDF 4: Object-Oriented Programming uses classes, objects, and inheritance."),
    Document(page_content="PDF 5: File handling uses open() and try-except blocks for error handling.")
]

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

query = "Python functions"

# Retrieve results
vector_results = vector_retriever.invoke(query)
bm25_results = bm25_retriever.invoke(query)

print("\nVECTOR SEARCH RESULTS")
for doc in vector_results:
    print(doc.page_content)

print("\nBM25 SEARCH RESULTS")
for doc in bm25_results:
    print(doc.page_content)
