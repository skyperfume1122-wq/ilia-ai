import os
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
import httpx
import uvicorn
from langdetect import detect, DetectorFactory

# برای پایدار بودن تشخیص زبان
DetectorFactory.seed = 0

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("🔑 لطفاً کلید OpenAI خود را در فایل .env با نام OPENAI_API_KEY قرار دهید.")

app = FastAPI(title="Ilia AI (VSCode Edition)")
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="templates"), name="static")

@app.get("/", response_class=HTMLResponse)
async def get_home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "reply": None})

@app.post("/", response_class=HTMLResponse)
async def chat(request: Request, message: str = Form(...)):
    if not message.strip():
        return templates.TemplateResponse("index.html", {"request": request, "reply": "پیام خالی است."})

    # تشخیص زبان پیام کاربر
    try:
        user_lang = detect(message)
    except:
        user_lang = "fa"  # اگر تشخیص نداد، پیش‌فرض فارسی

    if user_lang == "fa":
        system_prompt = "You are Ilia AI, a helpful Persian-speaking assistant."
    else:
        system_prompt = "You are Ilia AI, a helpful English-speaking assistant."

    headers = {"Authorization": f"Bearer {OPENAI_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": message}
        ]
    }

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
            data = r.json()
        
        # چاپ کامل پاسخ API برای بررسی مشکلات
        print("✅ پاسخ کامل API:", data)

        # استخراج امن پاسخ
        reply = data.get("choices", [{}])[0].get("message", {}).get("content", "❌ پاسخ مدل موجود نیست.")

    except Exception as e:
        reply = f"❌ خطا در تماس با مدل: {e}"

    return templates.TemplateResponse("index.html", {"request": request, "reply": reply, "message": message})

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

