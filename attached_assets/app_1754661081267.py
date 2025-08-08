import os, io, base64, asyncio, json
from typing import Any, Dict
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from aiogram import Bot
from aiogram.types import InputFile

# ====== CONFIG ======
BOT_TOKEN = os.getenv("TG_BOT_TOKEN", "")
BFL_API_KEY = os.getenv("BFL_API_KEY", "")
# Endpoint kept configurable in case BFL changes names/paths:
KONTEXT_ENDPOINT = os.getenv("KONTEXT_ENDPOINT", "https://api.bfl.ai/v1/flux-kontext-pro")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")  # optional: extra security on webhook path

if not BOT_TOKEN:
    raise RuntimeError("Missing TG_BOT_TOKEN in environment")
if not BFL_API_KEY:
    raise RuntimeError("Missing BFL_API_KEY in environment")

bot = Bot(BOT_TOKEN)
app = FastAPI()

async def _tg_get_file_url(file_id: str) -> str:
    async with httpx.AsyncClient(timeout=30) as cl:
        r = await cl.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getFile", params={"file_id": file_id})
        r.raise_for_status()
        file_path = r.json()["result"]["file_path"]
        return f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"

async def _download_bytes(url: str) -> bytes:
    async with httpx.AsyncClient(timeout=120) as cl:
        r = await cl.get(url)
        r.raise_for_status()
        return r.content

async def _image_to_b64(url: str) -> str:
    data = await _download_bytes(url)
    return base64.b64encode(data).decode()

async def _submit_kontext(prompt: str, input_image_b64: str) -> Dict[str, Any]:
    payload = {"prompt": prompt, "input_image": input_image_b64}
    headers = {"x-key": BFL_API_KEY, "accept": "application/json", "content-type": "application/json"}
    async with httpx.AsyncClient(timeout=120) as cl:
        r = await cl.post(KONTEXT_ENDPOINT, headers=headers, json=payload)
        r.raise_for_status()
        return r.json()

async def _poll_result(polling_url: str, tries: int = 40, delay_sec: float = 2.0) -> Dict[str, Any]:
    headers = {"x-key": BFL_API_KEY, "accept": "application/json"}
    async with httpx.AsyncClient(timeout=120) as cl:
        for _ in range(tries):
            pr = await cl.get(polling_url, headers=headers)
            pr.raise_for_status()
            data = pr.json()
            if data.get("status") == "succeeded":
                return data
            await asyncio.sleep(delay_sec)
    return {"status": "timeout"}

@app.get("/")
async def health():
    return {"ok": True}

# Telegram webhook endpoint
@app.post(f"/webhook{{secret:path}}")
async def telegram_webhook(secret: str, request: Request):
    # If you set WEBHOOK_SECRET, require it in path
    if WEBHOOK_SECRET and secret.strip("/") != f"/{WEBHOOK_SECRET}".strip("/"):
        return JSONResponse({"ok": False, "error": "bad secret"}, status_code=403)

    update = await request.json()
    message = update.get("message") or {}
    chat = (message.get("chat") or {})
    chat_id = chat.get("id")

    # Ensure we only handle messages with photos
    photos = message.get("photo") or []
    caption = (message.get("caption") or "").strip()

    if not photos:
        if chat_id:
            await bot.send_message(chat_id, "Send a *photo* with your edit in the *caption* 🙂", parse_mode="Markdown")
        return {"ok": True}

    # Get highest-res photo in array
    file_id = photos[-1]["file_id"]
    try:
        file_url = await _tg_get_file_url(file_id)
        img_b64 = await _image_to_b64(file_url)
    except Exception as e:
        if chat_id:
            await bot.send_message(chat_id, f"Could not download your image: {e}")
        return {"ok": False}

    prompt = caption or "subtle retouch, keep everything else the same"

    # Submit job to Kontext
    try:
        job = await _submit_kontext(prompt, img_b64)
        polling_url = job.get("polling_url") or job.get("pollingUrl") or job.get("url")
        if not polling_url:
            raise RuntimeError(f"No polling URL in response: {json.dumps(job)[:400]}")
    except Exception as e:
        if chat_id:
            await bot.send_message(chat_id, f"Kontext error submitting job: {e}")
        return {"ok": False}

    # Poll for result
    result = await _poll_result(polling_url)
    if result.get("status") != "succeeded":
        if chat_id:
            await bot.send_message(chat_id, "Timed out waiting for Kontext 😓 Try again or tweak your prompt.")
        return {"ok": True}

    # Prefer direct URL if present
    image_bytes: bytes
    if result.get("image_url"):
        try:
            image_bytes = await _download_bytes(result["image_url"])
        except Exception as e:
            if chat_id:
                await bot.send_message(chat_id, f"Could not download result: {e}")
            return {"ok": False}
    else:
        b64 = result.get("image_base64") or result.get("imageBase64")
        if not b64:
            if chat_id:
                await bot.send_message(chat_id, "No image data returned from Kontext.")
            return {"ok": False}
        image_bytes = base64.b64decode(b64)

    if chat_id:
        await bot.send_photo(chat_id, InputFile(io.BytesIO(image_bytes), filename="edit.png"), caption="Done ✅")
    return {"ok": True}
