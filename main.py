import os
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)

app = FastAPI()

# Folder for templates
templates = Jinja2Templates(directory="templates")

# Static folder (must exist)
app.mount("/static", StaticFiles(directory="static"), name="static")


# --------------------------
# MODE INSTRUCTIONS FUNCTION
# --------------------------

def get_mode_instructions(mode: str) -> str:
    mode = mode.lower()
    if mode == "idea":
        return "MODE: IDEA ENGINE. Focus on generating and refining AI-native business ideas."
    elif mode == "market":
        return "MODE: MARKET INTEL. Focus on structured market and customer research."
    elif mode == "competitor":
        return "MODE: COMPETITOR RADAR. Focus on mapping competitors and differentiation."
    elif mode == "automation":
        return "MODE: AUTOMATION ARCHITECT. Focus on automation workflows."
    elif mode == "pitch":
        return "MODE: PITCH & PLAN STUDIO. Focus on crafting pitches and validation plans."
    else:
        return "MODE: GENERAL FOUNDER SUPPORT."


# --------------------------
# HOMEPAGE ROUTE (THIS FIXES 404)
# --------------------------

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "response_text": None,
            "user_input": "",
            "selected_mode": "idea",
        },
    )


# --------------------------
# POST ROUTE FOR ANALYSIS
# --------------------------

@app.post("/analyze", response_class=HTMLResponse)
async def analyze(request: Request, mode: str = Form(...), user_input: str = Form(...)):
    mode_instructions = get_mode_instructions(mode)

    messages = [
        {"role": "system", "content": mode_instructions},
        {"role": "user", "content": user_input},
    ]

    try:
        completion = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=messages,
            temperature=0.5,
        )
        response_text = completion.choices[0].message.content

    except Exception as e:
        response_text = f"Error: {e}"

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "response_text": response_text,
            "user_input": user_input,
            "selected_mode": mode,
        },
    )
