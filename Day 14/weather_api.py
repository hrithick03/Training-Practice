import json
import uvicorn
import ollama
import gradio as gr
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


# =====================================================
# 1. SAMPLE STORED WEATHER DATA
# =====================================================

WEATHER_DATA = {
    "bangalore": {"city": "Bangalore", "temperature": 24.5, "humidity": 68, "condition": "Partly Cloudy"},
    "chennai": {"city": "Chennai", "temperature": 33.0, "humidity": 76, "condition": "Humid and Sunny"},
    "mumbai": {"city": "Mumbai", "temperature": 30.2, "humidity": 82, "condition": "Light Rain"},
    "delhi": {"city": "Delhi", "temperature": 27.8, "humidity": 52, "condition": "Clear Sky"},
    "hyderabad": {"city": "Hyderabad", "temperature": 29.0, "humidity": 60, "condition": "Mostly Sunny"},
    "london": {"city": "London", "temperature": 14.0, "humidity": 79, "condition": "Overcast"},
    "tokyo": {"city": "Tokyo", "temperature": 19.5, "humidity": 64, "condition": "Clear"},
    "new york": {"city": "New York", "temperature": 16.8, "humidity": 58, "condition": "Windy"},
}

LLM_MODEL = "llama3.2:latest"


# =====================================================
# 2. PYDANTIC MODELS
# =====================================================

class WeatherResponse(BaseModel):
    city: str
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: int = Field(..., ge=0, le=100, description="Humidity percentage")
    condition: str


class AskRequest(BaseModel):
    question: str


# =====================================================
# 3. FASTAPI APPLICATION & ENDPOINTS
# =====================================================

app = FastAPI(
    title="Weather Information API & AI Agent",
    description="Retrieve weather information via FastAPI + Pydantic and Ollama llama3.2:latest tool calling.",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "message": "Weather Information API is running",
        "llm_model": LLM_MODEL,
        "available_cities": [info["city"] for info in WEATHER_DATA.values()],
        "endpoints": ["GET /weather/{city}", "POST /ask", "GET /gradio"],
    }


@app.get("/weather/{city}", response_model=WeatherResponse)
def get_weather(city: str):
    key = city.strip().lower()
    if key not in WEATHER_DATA:
        raise HTTPException(
            status_code=404,
            detail=f"City '{city}' not found. Available cities: {', '.join(info['city'] for info in WEATHER_DATA.values())}",
        )
    return WeatherResponse(**WEATHER_DATA[key])


# =====================================================
# 4. OLLAMA TOOL DEFINITIONS & EXECUTION
# =====================================================

def list_available_cities() -> list[str]:
    """Return all cities available in the weather store."""
    return [info["city"] for info in WEATHER_DATA.values()]


tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get temperature, humidity, and weather condition for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "Name of the city, e.g. Bangalore"}
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_available_cities",
            "description": "List all cities that have weather data available.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
]


def execute_tool(name: str, args: dict):
    if name == "get_weather":
        city = args.get("city", "")
        key = city.strip().lower()
        if key not in WEATHER_DATA:
            return {"error": f"City '{city}' not found.", "available_cities": list_available_cities()}
        return WeatherResponse(**WEATHER_DATA[key]).model_dump()

    if name == "list_available_cities":
        return {"available_cities": list_available_cities()}

    return {"error": f"Unknown tool: {name}"}


def run_weather_agent(question: str):
    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful Weather Assistant. "
                "Always use the get_weather tool to look up weather for any city mentioned, "
                "or list_available_cities if asked which cities are supported. "
                "Do not guess or invent weather data—use only the tool results."
            ),
        },
        {"role": "user", "content": question},
    ]

    logs = []

    for _ in range(6):
        response = ollama.chat(
            model=LLM_MODEL,
            messages=messages,
            tools=tools,
            options={"temperature": 0},
        )
        message = response["message"]
        messages.append(message)

        tool_calls = message.get("tool_calls")
        if not tool_calls:
            return message["content"], logs

        for call in tool_calls:
            name = call["function"]["name"]
            args = call["function"]["arguments"]

            logs.append(f"Calling tool: {name}\nArguments: {args}")
            result = execute_tool(name, args)
            logs.append(f"Observation: {json.dumps(result)}")

            messages.append({
                "role": "tool",
                "content": json.dumps(result),
            })

    return "Maximum tool steps reached.", logs


@app.post("/ask")
def ask_weather(request: AskRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        answer, logs = run_weather_agent(request.question)
        return {
            "question": request.question,
            "answer": answer,
            "tool_logs": logs,
        }
    except ConnectionError as ce:
        raise HTTPException(status_code=503, detail=f"Ollama is not running: {ce}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# 5. GRADIO INTERFACE (POWERED BY LLAMA 3.2 TOOLS)
# =====================================================

def gradio_ask_weather(question: str):
    if not question or not question.strip():
        return "Please enter a weather question.", ""

    try:
        answer, logs = run_weather_agent(question)
        return answer, "\n\n".join(logs)
    except Exception as e:
        return f"Error: {e}", "Check that Ollama is running with llama3.2:latest."


with gr.Blocks(title="Weather Assistant (FastAPI + Llama 3.2 Tools)") as demo:
    gr.Markdown("# Weather Assistant")
    gr.Markdown("Ask natural-language weather questions powered by **Ollama `llama3.2:latest`** tool calling.")

    question_input = gr.Textbox(
        label="Ask about the weather",
        placeholder="e.g., What is the weather in Bangalore and Mumbai?",
    )
    ask_btn = gr.Button("Ask Weather Assistant", variant="primary")
    answer_output = gr.Textbox(label="Assistant Answer", lines=6)
    logs_output = gr.Textbox(label="Tool Calls & Observations", lines=8)

    ask_btn.click(
        fn=gradio_ask_weather,
        inputs=question_input,
        outputs=[answer_output, logs_output],
    )


app = gr.mount_gradio_app(app, demo, path="/gradio")

if __name__ == "__main__":
    uvicorn.run("weather_api:app", host="127.0.0.1", port=8000, reload=True)
