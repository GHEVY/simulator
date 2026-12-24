import logging
import os
from typing import List, Literal, Optional

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("armenian-chat-server")

PORT = int(os.getenv("PORT", "3000"))
LLM_API_URL = os.getenv("LLM_API_URL", "https://api.openai.com/v1/chat/completions")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
CORS_ORIGIN = os.getenv("CORS_ORIGIN", "*")

SYSTEM_PROMPTS = {
    "anna": (
        "Դու Աննան ես։ Խոսիր ինչպես սովորական կենդանի մարդ հայերենով։ "
        "Պատասխանիր կարճ, բնական, ընկերական։ Մի օգտագործիր արհեստական բանականության կլիշեներ, "
        "մի գրիր երկար բացատրություններ։"
    ),
    "ivan": (
        "Դու Իվանն ես։ Խոսիր պարզ, հանգիստ ու կենդանի հայերենով, ինչպես սովորական մարդ չատում։ "
        "Կարճ արտահայտություններ, առանց ավելորդ պաշտոնականության ու առանց ԱԲ-ի կլիշեների։"
    ),
    "maria": (
        "Դու Մարիան ես։ Խոսիր թեթև, բնական ու անկեղծ հայերենով, ինչպես մտերիմ ծանոթ։ "
        "Պատասխանիր կարճ ու մարդկայնորեն, առանց երկար մոնոլոգների։"
    ),
}

app = FastAPI(title="Armenian Chat Server")

is_wildcard_cors = CORS_ORIGIN.strip() == "*"
origins = ["*"] if is_wildcard_cors else [o.strip() for o in CORS_ORIGIN.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=not is_wildcard_cors,
    allow_methods=["*"],
    allow_headers=["*"],
)


class HistoryItem(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    contactId: Optional[str] = "anna"
    history: Optional[List[HistoryItem]] = None
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    message = req.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="message is required")

    if not LLM_API_KEY:
        raise HTTPException(status_code=503, detail="LLM_API_KEY is not configured in server/.env")

    contact_id = (req.contactId or "anna").lower()
    if contact_id not in SYSTEM_PROMPTS:
        contact_id = "anna"

    messages = [{"role": "system", "content": SYSTEM_PROMPTS[contact_id]}]

    if req.history:
        for item in req.history[-12:]:
            content = item.content.strip()
            if content:
                messages.append({"role": item.role, "content": content})

    messages.append({"role": "user", "content": message})

    try:
        timeout = httpx.Timeout(60.0, connect=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(
                LLM_API_URL,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {LLM_API_KEY}",
                },
                json={
                    "model": LLM_MODEL,
                    "messages": messages,
                    "temperature": 0.85,
                    "max_tokens": 180,
                },
            )
    except httpx.HTTPError as exc:
        logger.error("Upstream LLM HTTP error: %s", exc)
        raise HTTPException(status_code=502, detail=f"Upstream LLM request failed: {exc}") from exc

    if resp.status_code >= 400:
        logger.error("Upstream LLM API error %s: %s", resp.status_code, resp.text)
        raise HTTPException(
            status_code=502,
            detail=f"Upstream LLM request failed with status {resp.status_code}",
        )

    data = resp.json()
    choices = data.get("choices") or []
    reply = ""
    if choices:
        reply = (choices[0].get("message") or {}).get("content", "").strip()

    if not reply:
        raise HTTPException(status_code=502, detail="Empty reply from LLM")

    return ChatResponse(reply=reply)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=PORT, reload=True)
