import pandas as pd

# Frozen evaluation dataset for comparing Chatbot V1 vs Chatbot V2 over API documentation
data = [
    {
        "category": "endpoint_lookup",
        "question": "What HTTP method is used to create a new order in /v2/orders?",
        "expected_answer": "POST",
        "expected_source": "orders_api.md",
        "v1_answer": "Use POST /v2/orders to create a new order.",
        "v2_answer": "Use POST /v2/orders with a JSON body containing items and customer_id.",
    },
    {
        "category": "authentication",
        "question": "How do you authenticate requests to the API?",
        "expected_answer": "Bearer token in the Authorization header",
        "expected_source": "auth.md",
        "v1_answer": "Pass your API key in the X-API-Key header.",  # outdated/incorrect
        "v2_answer": "Include a Bearer token in the Authorization header: Authorization: Bearer <token>.",
    },
    {
        "category": "error_handling",
        "question": "What does HTTP 429 mean?",
        "expected_answer": "Too Many Requests (rate limit exceeded)",
        "expected_source": "errors.md",
        "v1_answer": "429 means Too Many Requests; you exceeded the rate limit.",
        "v2_answer": "429 Too Many Requests: rate limit exceeded. Retry after the Retry-After header.",
    },
    {
        "category": "out_of_scope",
        "question": "Does the API support GraphQL?",
        "expected_answer": "No, only REST is supported / Information not found",
        "expected_source": "overview.md",
        "v1_answer": "Yes, send GraphQL queries to /graphql.",  # hallucination
        "v2_answer": "The documentation only covers REST endpoints; GraphQL is not mentioned.",
    },
]

df = pd.DataFrame(data)
df.to_csv(r"d:\Python\Day 17\api_doc_eval_dataset.csv", index=False)
print("=== API Documentation Chatbot Evaluation Dataset ===")
print(df[["category", "question", "expected_answer"]])
