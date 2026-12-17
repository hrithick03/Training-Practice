import json
import requests
import uvicorn
import ollama
import gradio as gr
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


LLM_MODEL = "llama3.2:latest"


# =====================================================
# 1. PYDANTIC MODELS
# =====================================================

class WeatherResponse(BaseModel):
    city: str
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: int = Field(..., ge=0, le=100, description="Humidity percentage")
    condition: str


class AskRequest(BaseModel):
    question: str


# =====================================================
# 2. LIVE WEATHER HELPER (wttr.in)
# =====================================================

def weather(city: str) -> WeatherResponse:
    city_clean = city.strip()
    if not city_clean:
        raise HTTPException(status_code=400, detail="City name cannot be empty.")

    try:
        url = f"https://wttr.in/{city_clean}?format=j1"
        resp = requests.get(url, timeout=10)
    except requests.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Weather service unavailable: {e}")

    if resp.status_code >= 400:
        raise HTTPException(status_code=404, detail=f"City '{city}' not found.")

    try:
        data = resp.json()
        current = data["current_condition"][0]
        area = data.get("nearest_area", [{}])[0].get("areaName", [{}])[0].get("value", city_clean)
        return WeatherResponse(
            city=area,
            temperature=float(current["temp_C"]),
            humidity=int(current["humidity"]),
            condition=current["weatherDesc"][0]["value"].strip(),
        )
    except (KeyError, IndexError, ValueError):
        raise HTTPException(status_code=404, detail=f"City '{city}' not found.")


# =====================================================
# 3. FASTAPI APPLICATION & ENDPOINTS
# =====================================================

app = FastAPI(
    title="Weather Information API & AI Agent",
    description="Retrieve live weather information via FastAPI + wttr.in + Pydantic and Ollama llama3.2:latest tool calling.",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "message": "Live Weather Information API is running",
        "llm_model": LLM_MODEL,
        "endpoints": ["GET /weather/{city}", "POST /ask", "GET /gradio"],
    }


@app.get("/weather/{city}", response_model=WeatherResponse)
def get_weather(city: str):
    return weather(city)


# =====================================================
# 4. OLLAMA TOOL DEFINITIONS & EXECUTION
# =====================================================

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get live temperature, humidity, and weather condition for any city using wttr.in.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "Name of the city, e.g. Bangalore"}
                },
                "required": ["city"],
            },
        },
    }
]


def execute_tool(name: str, args: dict):
    if name == "get_weather":
        city = args.get("city", "")
        try:
            return weather(city).model_dump()
        except HTTPException as he:
            return {"error": he.detail}

    return {"error": f"Unknown tool: {name}"}


def run_weather_agent(question: str):
    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful Weather Assistant. "
                "Always use the get_weather tool to fetch live weather for any city mentioned. "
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


with gr.Blocks(title="Weather Assistant (FastAPI + Live wttr.in + Llama 3.2)") as demo:
    gr.Markdown("# Live Weather Assistant")
    gr.Markdown("Ask natural-language weather questions powered by **live `wttr.in`** and **Ollama `llama3.2:latest`** tool calling.")

    question_input = gr.Textbox(
        label="Ask about the weather",
        placeholder="e.g., What is the weather in Bangalore and Tokyo?",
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
