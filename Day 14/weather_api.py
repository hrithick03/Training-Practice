import uvicorn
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


# =====================================================
# 2. PYDANTIC RESPONSE MODEL
# =====================================================

class WeatherResponse(BaseModel):
    city: str
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: int = Field(..., ge=0, le=100, description="Humidity percentage")
    condition: str


# =====================================================
# 3. FASTAPI APPLICATION & ENDPOINTS
# =====================================================

app = FastAPI(
    title="Weather Information API",
    description="Retrieve weather information for cities using sample stored data.",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "message": "Weather Information API is running",
        "available_cities": [info["city"] for info in WEATHER_DATA.values()],
        "endpoints": ["GET /weather/{city}", "GET /gradio"],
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
# 4. GRADIO INTERFACE
# =====================================================

def gradio_get_weather(city: str) -> str:
    if not city or not city.strip():
        return "Please enter a city name."

    key = city.strip().lower()
    if key not in WEATHER_DATA:
        available = ", ".join(info["city"] for info in WEATHER_DATA.values())
        return f"City '{city}' not found.\nAvailable cities: {available}"

    data = WeatherResponse(**WEATHER_DATA[key])
    return (
        f"City: {data.city}\n"
        f"Temperature: {data.temperature} °C\n"
        f"Humidity: {data.humidity}%\n"
        f"Condition: {data.condition}"
    )


with gr.Blocks(title="Weather Information") as demo:
    gr.Markdown("# Weather Information")
    gr.Markdown("Enter a city name to retrieve temperature, humidity, and weather conditions.")

    city_input = gr.Textbox(
        label="City Name",
        placeholder="e.g., Bangalore, Chennai, Mumbai, Delhi, London",
    )
    fetch_btn = gr.Button("Get Weather", variant="primary")
    weather_output = gr.Textbox(label="Weather Details", lines=5)

    fetch_btn.click(
        fn=gradio_get_weather,
        inputs=city_input,
        outputs=weather_output,
    )


app = gr.mount_gradio_app(app, demo, path="/gradio")

if __name__ == "__main__":
    uvicorn.run("weather_api:app", host="127.0.0.1", port=8000, reload=True)
