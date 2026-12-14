import os
from sentence_transformers import CrossEncoder
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.retrievers import BM25Retriever
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_classic.retrievers import MultiQueryRetriever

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

# Initialize local LLM and Multi-query retriever
llm = ChatOllama(
    model="llama3.2",
    temperature=0
)
multi_query_retriever = MultiQueryRetriever.from_llm(
    retriever=vector_retriever,
    llm=llm
)

query = "functions"

# Retrieve results
vector_results = vector_retriever.invoke(query)
bm25_results = bm25_retriever.invoke(query)
multi_query_results = multi_query_retriever.invoke(query)

print("\nVECTOR SEARCH RESULTS")
for doc in vector_results:
    print(f"[{os.path.basename(doc.metadata['source'])}]\n{doc.page_content}\n")

print("\nBM25 SEARCH RESULTS")
for doc in bm25_results:
    print(f"[{os.path.basename(doc.metadata['source'])}]\n{doc.page_content}\n")

print("\nMULTI QUERY RESULTS")
for i, doc in enumerate(multi_query_results):
    print(f"\nDocument {i+1} [{os.path.basename(doc.metadata['source'])}]")
    print(doc.page_content)

# Combine unique candidates from Vector, BM25, and Multi-Query results
candidate_docs = []
seen_contents = set()
for doc in vector_results + bm25_results + multi_query_results:
    if doc.page_content not in seen_contents:
        seen_contents.add(doc.page_content)
        candidate_docs.append(doc)

# Load Cross Encoder
reranker = CrossEncoder(
    "BAAI/bge-reranker-base"
)

# Create query-document pairs
pairs = [
    [query, doc.page_content]
    for doc in candidate_docs
]

# Calculate relevance scores
scores = reranker.predict(pairs)

# Combine scores and documents
ranked_results = sorted(
    zip(scores, candidate_docs),
    key=lambda x: x[0],
    reverse=True
)

print("\nRERANKED DOCUMENTS")
for score, doc in ranked_results:
    print("\nScore:", round(float(score), 4))
    print("Source:", os.path.basename(doc.metadata["source"]))
    print("Content:", doc.page_content)
