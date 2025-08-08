import os, io, base64, asyncio, json
from typing import Any, Dict
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from aiogram import Bot
from aiogram.types import BufferedInputFile

# ====== CONFIG ======
BOT_TOKEN = os.getenv("TG_BOT_TOKEN", "8446882375:AAF_FBtWe5zwbHYmzGi3DAtPXE93DVTh6vE")
BFL_API_KEY = os.getenv("BFL_API_KEY", "7655f1e8-10b5-49c6-af17-fa9f80ef8718")
# Endpoint kept configurable in case BFL changes names/paths:
KONTEXT_ENDPOINT = os.getenv("KONTEXT_ENDPOINT", "https://api.bfl.ai/v1/flux-kontext-pro")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "magic-door-42")

if not BOT_TOKEN:
    raise RuntimeError("Missing TG_BOT_TOKEN in environment")
if not BFL_API_KEY:
    raise RuntimeError("Missing BFL_API_KEY in environment")

bot = Bot(BOT_TOKEN)
app = FastAPI(title="Flux Kontext Telegram Bot", description="AI-powered image editing bot")

# Static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

async def _tg_get_file_url(file_id: str) -> str:
    """Get file URL from Telegram file_id"""
    async with httpx.AsyncClient(timeout=30) as cl:
        r = await cl.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getFile", params={"file_id": file_id})
        r.raise_for_status()
        file_path = r.json()["result"]["file_path"]
        return f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"

async def _download_bytes(url: str) -> bytes:
    """Download file content as bytes"""
    async with httpx.AsyncClient(timeout=120) as cl:
        r = await cl.get(url)
        r.raise_for_status()
        return r.content

async def _image_to_b64(url: str) -> str:
    """Convert image from URL to base64 string"""
    data = await _download_bytes(url)
    return base64.b64encode(data).decode()

async def _submit_kontext(prompt: str, input_image_b64: str) -> Dict[str, Any]:
    """Submit image editing job to Flux Kontext API"""
    payload = {"prompt": prompt, "input_image": input_image_b64}
    headers = {"x-key": BFL_API_KEY, "accept": "application/json", "content-type": "application/json"}
    async with httpx.AsyncClient(timeout=120) as cl:
        r = await cl.post(KONTEXT_ENDPOINT, headers=headers, json=payload)
        r.raise_for_status()
        return r.json()

async def _poll_result(polling_url: str, tries: int = 40, delay_sec: float = 2.0) -> Dict[str, Any]:
    """Poll for job completion result"""
    headers = {"x-key": BFL_API_KEY, "accept": "application/json"}
    async with httpx.AsyncClient(timeout=120) as cl:
        for _ in range(tries):
            pr = await cl.get(polling_url, headers=headers)
            pr.raise_for_status()
            data = pr.json()
            if data.get("status") == "succeeded":
                return data
            elif data.get("status") == "failed":
                return data
            await asyncio.sleep(delay_sec)
    return {"status": "timeout"}

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main dashboard showing bot status and webhook info"""
    # Get bot info to verify token
    try:
        async with httpx.AsyncClient(timeout=10) as cl:
            r = await cl.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getMe")
            r.raise_for_status()
            bot_info = r.json()["result"]
    except Exception as e:
        bot_info = {"error": str(e)}
    
    # Get current webhook info
    try:
        async with httpx.AsyncClient(timeout=10) as cl:
            r = await cl.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getWebhookInfo")
            r.raise_for_status()
            webhook_info = r.json()["result"]
    except Exception as e:
        webhook_info = {"error": str(e)}
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "bot_info": bot_info,
        "webhook_info": webhook_info,
        "webhook_secret": WEBHOOK_SECRET,
        "base_url": str(request.base_url).rstrip("/")
    })

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok", "service": "flux-kontext-bot"}

@app.post("/set-webhook")
async def set_webhook(request: Request):
    """Set the Telegram webhook URL"""
    data = await request.json()
    webhook_url = data.get("webhook_url")
    
    if not webhook_url:
        return JSONResponse({"error": "webhook_url required"}, status_code=400)
    
    try:
        async with httpx.AsyncClient(timeout=30) as cl:
            r = await cl.post(
                f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook",
                json={"url": webhook_url}
            )
            r.raise_for_status()
            result = r.json()
            return result
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

# Telegram webhook endpoint
# Keep track of processed messages to prevent duplicates
processed_messages = set()

@app.post(f"/webhook/{WEBHOOK_SECRET}")
async def telegram_webhook(request: Request):
    """Handle incoming Telegram webhook updates"""
    try:
        update = await request.json()
    except Exception as e:
        return JSONResponse({"ok": False, "error": f"Invalid JSON: {e}"}, status_code=400)
    
    message = update.get("message") or {}
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    message_id = message.get("message_id")
    
    # Prevent processing duplicate messages
    if message_id and message_id in processed_messages:
        return {"ok": True}
    if message_id:
        processed_messages.add(message_id)
        # Keep only last 1000 message IDs to prevent memory bloat
        if len(processed_messages) > 1000:
            processed_messages.clear()
    
    # Handle start command
    if message.get("text", "").strip().lower() in ["/start", "/help"]:
        if chat_id:
            help_text = (
                "🎨 *Flux Kontext Image Editor Bot*\n\n"
                "Send me a photo with a caption describing the edit you want!\n\n"
                "*Examples:*\n"
                "• 'make the sky more dramatic'\n"
                "• 'change hair color to blonde'\n"
                "• 'add sunglasses'\n"
                "• 'make it look vintage'\n\n"
                "The bot will process your image and send back the edited version."
            )
            await bot.send_message(chat_id, help_text, parse_mode="Markdown")
        return {"ok": True}
    
    # Ensure we only handle messages with photos
    photos = message.get("photo") or []
    caption = (message.get("caption") or "").strip()
    
    if not photos:
        if chat_id:
            await bot.send_message(
                chat_id, 
                "📸 Send me a *photo* with your editing instructions in the *caption*!\n\n"
                "Example: Send a photo with caption 'make the background more colorful'", 
                parse_mode="Markdown"
            )
        return {"ok": True}
    
    if not caption:
        if chat_id:
            await bot.send_message(
                chat_id,
                "✏️ Please add a *caption* to your photo describing the edit you want!\n\n"
                "Example: 'make the sky more dramatic' or 'change the mood to vintage'",
                parse_mode="Markdown"
            )
        return {"ok": True}
    
    # Send processing message
    processing_msg = None
    if chat_id:
        processing_msg = await bot.send_message(
            chat_id, 
            "🎨 Processing your image with Flux Kontext...\n"
            f"Edit request: _{caption}_", 
            parse_mode="Markdown"
        )
    
    # Get highest-res photo in array
    file_id = photos[-1]["file_id"]
    try:
        file_url = await _tg_get_file_url(file_id)
        img_b64 = await _image_to_b64(file_url)
    except Exception as e:
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ Could not download your image: {e}",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": False, "error": str(e)}
    
    # Submit job to Kontext
    try:
        job = await _submit_kontext(caption, img_b64)
        polling_url = job.get("polling_url") or job.get("pollingUrl") or job.get("url")
        if not polling_url:
            raise RuntimeError(f"No polling URL in response: {json.dumps(job)[:400]}")
        
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text="⏳ Image submitted to Flux Kontext. Waiting for results...",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
            
    except Exception as e:
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ Kontext API error: {e}",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": False, "error": str(e)}
    
    # Poll for result
    result = await _poll_result(polling_url)
    
    if result.get("status") == "failed":
        error_msg = result.get("error", "Unknown error")
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ Processing failed: {error_msg}\n\nTry a different prompt or image.",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": True}
    
    if result.get("status") != "succeeded":
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text="⏰ Request timed out. The API might be busy.\n\nPlease try again in a few minutes.",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": True}
    
    # Get result image
    image_bytes: bytes
    if result.get("image_url"):
        try:
            image_bytes = await _download_bytes(result["image_url"])
        except Exception as e:
            if chat_id and processing_msg:
                await bot.edit_message_text(
                    text=f"❌ Could not download result: {e}",
                    chat_id=chat_id,
                    message_id=processing_msg.message_id
                )
            return {"ok": False, "error": str(e)}
    else:
        b64 = result.get("image_base64") or result.get("imageBase64")
        if not b64:
            if chat_id and processing_msg:
                await bot.edit_message_text(
                    text="❌ No image data returned from Kontext API.",
                    chat_id=chat_id,
                    message_id=processing_msg.message_id
                )
            return {"ok": False, "error": "No image data"}
        image_bytes = base64.b64decode(b64)
    
    # Send result
    if chat_id:
        try:
            if processing_msg:
                await bot.delete_message(chat_id, processing_msg.message_id)
        except:
            pass  # Message might already be deleted
        
        await bot.send_photo(
            chat_id, 
            BufferedInputFile(image_bytes, filename="edited_image.png"),
            caption=f"✅ *Edit completed!*\n\nPrompt: _{caption}_",
            parse_mode="Markdown"
        )
    
    return {"ok": True}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
