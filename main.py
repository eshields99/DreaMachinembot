import os, io, base64, asyncio, json
from typing import Any, Dict
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from aiogram import Bot
from aiogram.types import BufferedInputFile

# Import database components
try:
    import sys
    sys.path.append('/home/runner/workspace')
    from server.storage import storage
except ImportError:
    print("Warning: Could not import database storage. Running in fallback mode.")
    storage = None

# ====== CONFIG ======
BOT_TOKEN = os.getenv("TG_BOT_TOKEN", "8446882375:AAF_FBtWe5zwbHYmzGi3DAtPXE93DVTh6vE")
BFL_API_KEY = os.getenv("BFL_API_KEY", "7655f1e8-10b5-49c6-af17-fa9f80ef8718")
# Endpoint kept configurable in case BFL changes names/paths:
KONTEXT_ENDPOINT = os.getenv("KONTEXT_ENDPOINT", "https://api.bfl.ai/v1/flux-kontext-pro")
FLUX_PRO_ENDPOINT = os.getenv("FLUX_PRO_ENDPOINT", "https://api.bfl.ai/v1/flux-pro-1.1")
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
    payload = {
        "prompt": prompt, 
        "input_image": input_image_b64,
        "safety_tolerance": 5  # Less restrictive content filtering (0-6 scale)
    }
    headers = {"x-key": BFL_API_KEY, "accept": "application/json", "content-type": "application/json"}
    async with httpx.AsyncClient(timeout=120) as cl:
        r = await cl.post(KONTEXT_ENDPOINT, headers=headers, json=payload)
        r.raise_for_status()
        return r.json()

async def _submit_flux_pro(prompt: str) -> Dict[str, Any]:
    """Submit text-to-image generation job to Flux Pro API"""
    payload = {
        "prompt": prompt,
        "aspect_ratio": "1:1",  # Default to square images
        "output_format": "jpeg",
        "safety_tolerance": 5  # Less restrictive content filtering (0-6 scale)
    }
    headers = {"x-key": BFL_API_KEY, "accept": "application/json", "content-type": "application/json"}
    async with httpx.AsyncClient(timeout=120) as cl:
        r = await cl.post(FLUX_PRO_ENDPOINT, headers=headers, json=payload)
        r.raise_for_status()
        return r.json()

async def _poll_result(polling_url: str, request_id: str, tries: int = 60, delay_sec: float = 1.0) -> Dict[str, Any]:
    """Poll for job completion result using BFL API format"""
    headers = {"x-key": BFL_API_KEY, "accept": "application/json"}
    async with httpx.AsyncClient(timeout=120) as cl:
        for i in range(tries):
            # Use the polling_url directly as returned by BFL API
            pr = await cl.get(polling_url, headers=headers)
            pr.raise_for_status()
            data = pr.json()
            
            status = data.get("status")
            print(f"Poll {i+1}: Status = {status}")  # Debug logging
            
            if status == "Ready":
                return data
            elif status in ["Error", "Failed", "failed"]:
                return data
            elif status == "Content Moderated":
                # Handle content moderation specifically
                moderation_reasons = data.get("details", {}).get("Moderation Reasons", [])
                return {"status": "content_moderated", "reasons": moderation_reasons}
            elif status == "Pending":
                # BFL API returns "Pending" while processing
                await asyncio.sleep(delay_sec)
                continue
            else:
                print(f"Unknown status: {status}, data: {data}")  # Debug logging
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
                "🎨 *AI Image Bot - Flux Kontext & Pro*\n\n"
                "📸 *Image Editing*: Send a photo with caption\n"
                "• 'make the sky more dramatic'\n"
                "• 'change hair color to blonde'\n"
                "• 'add sunglasses'\n\n"
                "✨ *Image Generation*: Send just text\n"
                "• 'a majestic mountain at sunset'\n"
                "• 'a cute cat wearing a hat'\n"
                "• 'cyberpunk city at night'\n\n"
                "💬 *Reply to Edit*: Reply to any generated image with edit prompt\n"
                "• Reply: 'make this more colorful'\n"
                "• Reply: 'add a sunset background'\n\n"
                "The bot will either edit your photo or generate a new image!"
            )
            await bot.send_message(chat_id, help_text, parse_mode="Markdown")
        return {"ok": True}
    
    # Check if this is a reply to a bot message with an image
    reply_to_message = message.get("reply_to_message")
    if reply_to_message:
        reply_text = (message.get("text") or "").strip()
        if reply_text:
            # Check if replied message is from our bot and has a photo
            replied_from = reply_to_message.get("from", {})
            replied_photos = reply_to_message.get("photo") or []
            
            if replied_from.get("is_bot") and replied_photos and chat_id:
                # This is a reply to a bot-generated image - edit it!
                return await _handle_reply_edit(chat_id, replied_photos, reply_text)
    
    # Check if message has photos or just text
    photos = message.get("photo") or []
    caption = (message.get("caption") or "").strip()
    text_only = (message.get("text") or "").strip()
    
    # Route 1: Photo with caption = Image Editing (Flux Kontext)
    if photos and caption:
        if chat_id:
            return await _handle_image_editing(chat_id, photos, caption)
        return {"ok": True}
    
    # Route 2: Just text = Image Generation (Flux Pro)
    elif text_only and not photos:
        if chat_id:
            return await _handle_image_generation(chat_id, text_only)
        return {"ok": True}
    
    # Route 3: Photo without caption
    elif photos and not caption:
        if chat_id:
            await bot.send_message(
                chat_id,
                "✏️ Please add a *caption* to your photo describing the edit you want!\n\n"
                "Example: 'make the sky more dramatic' or 'change the mood to vintage'",
                parse_mode="Markdown"
            )
        return {"ok": True}
    
    # Route 4: No content
    else:
        if chat_id:
            await bot.send_message(
                chat_id, 
                "🤖 Send me:\n\n"
                "📸 *Photo + Caption* = Edit your image\n"
                "✨ *Text Only* = Generate new image\n\n"
                "Try: 'a beautiful sunset over mountains'", 
                parse_mode="Markdown"
            )
        return {"ok": True}

async def _handle_reply_edit(chat_id: int, photos: list, edit_prompt: str) -> Dict[str, Any]:
    """Handle editing a generated image via reply"""
    
    # Send processing message
    processing_msg = None
    if chat_id:
        processing_msg = await bot.send_message(
            chat_id, 
            "🎨 Editing your generated image with Flux Kontext...\n"
            f"Edit request: _{edit_prompt}_", 
            parse_mode="Markdown"
        )
    
    # Get highest-res photo from the replied message
    file_id = photos[-1]["file_id"]
    try:
        file_url = await _tg_get_file_url(file_id)
        img_b64 = await _image_to_b64(file_url)
    except Exception as e:
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ Could not download the image: {e}",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": False, "error": str(e)}
    
    # Submit job to Kontext
    try:
        job = await _submit_kontext(edit_prompt, img_b64)
        print(f"Reply Edit - Kontext API Response: {job}")  # Debug logging
        
        # BFL API returns 'id' and 'polling_url'
        request_id = job.get("id")
        polling_url = job.get("polling_url")
        
        if not polling_url or not request_id:
            raise RuntimeError(f"Missing required fields in API response: {json.dumps(job)[:400]}")
        
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text="⏳ Edit request submitted to Flux Kontext. Processing...",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
            
    except Exception as e:
        error_msg = str(e)
        print(f"Reply Edit - Kontext API Error: {error_msg}")  # Debug logging
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ Kontext API error: {error_msg}",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": False, "error": error_msg}
    
    # Poll for result and handle response
    return await _handle_api_result(chat_id, processing_msg, polling_url, request_id, edit_prompt, "reply_edit")

async def _handle_image_editing(chat_id: int, photos: list, caption: str) -> Dict[str, Any]:
    """Handle image editing with Flux Kontext"""
    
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
        print(f"Kontext API Response: {job}")  # Debug logging
        
        # BFL API returns 'id' and 'polling_url'
        request_id = job.get("id")
        polling_url = job.get("polling_url")
        
        if not polling_url or not request_id:
            raise RuntimeError(f"Missing required fields in API response: {json.dumps(job)[:400]}")
        
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text="⏳ Image submitted to Flux Kontext. Waiting for results...",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
            
    except Exception as e:
        error_msg = str(e)
        print(f"Kontext API Error: {error_msg}")  # Debug logging
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ Kontext API error: {error_msg}",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": False, "error": error_msg}
    
    # Poll for result and handle response
    return await _handle_api_result(chat_id, processing_msg, polling_url, request_id, caption, "edit")

async def _handle_image_generation(chat_id: int, prompt: str) -> Dict[str, Any]:
    """Handle text-to-image generation with Flux Pro"""
    # Send processing message
    processing_msg = None
    if chat_id:
        processing_msg = await bot.send_message(
            chat_id, 
            "✨ Generating new image with Flux Pro...\n"
            f"Prompt: _{prompt}_", 
            parse_mode="Markdown"
        )
    
    # Submit job to Flux Pro
    try:
        job = await _submit_flux_pro(prompt)
        print(f"Flux Pro API Response: {job}")  # Debug logging
        
        # BFL API returns 'id' and 'polling_url'
        request_id = job.get("id")
        polling_url = job.get("polling_url")
        
        if not polling_url or not request_id:
            raise RuntimeError(f"Missing required fields in API response: {json.dumps(job)[:400]}")
        
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text="⏳ Request submitted to Flux Pro. Generating your image...",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
            
    except Exception as e:
        error_msg = str(e)
        print(f"Flux Pro API Error: {error_msg}")  # Debug logging
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ Flux Pro API error: {error_msg}",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": False, "error": error_msg}
    
    # Poll for result and handle response
    return await _handle_api_result(chat_id, processing_msg, polling_url, request_id, prompt, "generate")

async def _handle_api_result(chat_id: int, processing_msg, polling_url: str, request_id: str, user_prompt: str, action_type: str) -> Dict[str, Any]:
    """Handle API result polling and response for both editing and generation"""
    # Poll for result
    result = await _poll_result(polling_url, request_id)
    
    if result.get("status") in ["Error", "Failed", "failed"]:
        error_msg = result.get("error", result.get("message", "Unknown error"))
        print(f"Processing failed: {error_msg}")  # Debug logging
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ Processing failed: {error_msg}\n\nTry a different prompt or image.",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": True}
    
    if result.get("status") == "content_moderated":
        reasons = result.get("reasons", [])
        print(f"Content moderated: {reasons}")  # Debug logging
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text="🔒 Your request was flagged by the content filter.\n\nTry with a different prompt. The AI safety system is quite sensitive.",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": True}
    
    if result.get("status") != "Ready":
        print(f"Unexpected final status: {result.get('status')}")  # Debug logging
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text="⏰ Request timed out. The API might be busy.\n\nPlease try again in a few minutes.",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": True}
    
    # Get result image - BFL API returns result in 'result' field
    result_data = result.get("result", {})
    image_url = result_data.get("sample")  # BFL API uses 'sample' field for image URL
    
    if not image_url:
        print(f"No image URL found. Result data: {result_data}")  # Debug logging
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text="❌ No image URL returned from API.",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": False, "error": "No image URL"}
    
    try:
        image_bytes = await _download_bytes(image_url)
    except Exception as e:
        print(f"Failed to download image: {e}")  # Debug logging
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ Could not download result: {e}",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": False, "error": str(e)}
    
    # Send result
    if chat_id:
        try:
            if processing_msg:
                await bot.delete_message(chat_id, processing_msg.message_id)
        except:
            pass  # Message might already be deleted
        
        # Different captions for editing vs generation
        if action_type == "edit":
            caption_text = f"✅ *Edit completed!*\n\nPrompt: _{user_prompt}_"
            filename = "edited_image.jpg"
            artwork_type = "edit"
        elif action_type == "reply_edit":
            caption_text = f"🎨 *Generated image edited!*\n\nEdit: _{user_prompt}_"
            filename = "reply_edited_image.jpg"
            artwork_type = "reply_edit"
        else:
            caption_text = f"✨ *Image generated!*\n\nPrompt: _{user_prompt}_"
            filename = "generated_image.jpg"
            artwork_type = "generate"
        
        # Send the image
        message = await bot.send_photo(
            chat_id, 
            BufferedInputFile(image_bytes, filename=filename),
            caption=caption_text,
            parse_mode="Markdown"
        )
        
        # Save artwork to database if storage is available
        if storage:
            try:
                # Try to find or create user by telegram chat_id
                user = await storage.getUserByTelegram(str(chat_id))
                if not user:
                    user = await storage.upsertUser({
                        "telegramId": str(chat_id),
                        "subscriptionStatus": "free",
                        "freeGenerationsUsed": 0
                    })
                
                # Save the artwork
                await storage.createArtwork({
                    "userId": user.id,
                    "prompt": user_prompt,
                    "imageUrl": image_url,
                    "type": artwork_type,
                    "telegramMessageId": str(message.message_id)
                })
                
                # Update free generation count for non-pro users
                if user["subscriptionStatus"] != "active" and artwork_type == "generate":
                    new_count = (user.get("freeGenerationsUsed") or 0) + 1
                    await storage.updateUserSubscription(
                        user["id"], 
                        subscriptionStatus=user["subscriptionStatus"]
                    )
                    
                    # Notify if approaching limit
                    remaining = 5 - new_count
                    if remaining == 2:
                        await bot.send_message(
                            chat_id,
                            f"💡 You have {remaining} free generations left. Upgrade to Pro for unlimited creations!",
                            parse_mode="Markdown"
                        )
                    elif remaining == 0:
                        await bot.send_message(
                            chat_id,
                            "🚀 *Free generations used up!*\n\nUpgrade to Dream Machine Pro for unlimited AI art generation.\n\nVisit our web app to subscribe!",
                            parse_mode="Markdown"
                        )
                        
            except Exception as e:
                print(f"Database error: {e}")
                # Continue anyway - don't fail the user experience
                pass
    
    return {"ok": True}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
