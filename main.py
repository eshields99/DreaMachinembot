import os, io, base64, asyncio, json
from typing import Any, Dict
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from aiogram import Bot
from aiogram.types import BufferedInputFile

# Database storage - the bot runs independently from the web app database
# User activity tracking could be added later via API calls to the web app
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
        "width": 1024,
        "height": 1024,
        "prompt_upsampling": True,
        "safety_tolerance": 5  # Less restrictive content filtering (0-6 scale)
    }
    headers = {"x-key": BFL_API_KEY, "accept": "application/json", "content-type": "application/json"}
    async with httpx.AsyncClient(timeout=120) as cl:
        r = await cl.post(FLUX_PRO_ENDPOINT, headers=headers, json=payload)
        r.raise_for_status()
        return r.json()

# ====== WEB ROUTES ======

@app.get("/health")
async def health():
    return {"status": "ok", "service": "telegram-bot", "webhook_configured": bool(WEBHOOK_SECRET)}

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Web dashboard for the bot"""
    bot_info = None
    try:
        # Get bot information
        async with httpx.AsyncClient(timeout=10) as cl:
            r = await cl.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getMe")
            r.raise_for_status()
            bot_info = r.json()["result"]
    except Exception as e:
        print(f"Error fetching bot info: {e}")
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "bot_info": bot_info,
        "webhook_path": f"/webhook/{WEBHOOK_SECRET}",
    })

# ====== TELEGRAM WEBHOOK ======

@app.post(f"/webhook/{WEBHOOK_SECRET}")
async def telegram_webhook(request: Request):
    """Handle incoming Telegram updates"""
    
    try:
        update = await request.json()
    except Exception as e:
        print(f"Webhook JSON error: {e}")
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    
    # Handle regular messages
    if "message" in update:
        message = update["message"]
        chat_id = message["chat"]["id"]
        user_id = message["from"]["id"]
        username = message["from"].get("username", "Unknown")
        
        print(f"Message from @{username} (ID: {user_id})")
        
        # Handle photo + caption (image editing)
        if "photo" in message and "caption" in message:
            return await _handle_image_editing(chat_id, message)
        
        # Handle text-only messages (image generation or commands)
        elif "text" in message:
            text = message["text"].strip()
            
            # Handle commands
            if text.startswith('/'):
                return await _handle_command(chat_id, text, username)
            
            # Handle text-to-image generation
            else:
                return await _handle_image_generation(chat_id, text)
        
        # Handle photo without caption
        elif "photo" in message:
            await bot.send_message(
                chat_id, 
                "✏️ *Please send your photo with a caption describing the edit you want!*\n\n"
                "Example: Send photo with caption 'make the sky more dramatic'",
                parse_mode="Markdown"
            )
            return {"ok": True}
    
    # Handle reply-to-edit: user replies to bot's image with edit request
    elif "message" in update and "reply_to_message" in update["message"]:
        message = update["message"]
        chat_id = message["chat"]["id"]
        reply_msg = message["reply_to_message"]
        
        # Check if replying to bot's message with photo
        if (reply_msg.get("from", {}).get("is_bot") and 
            "photo" in reply_msg and 
            "text" in message):
            
            return await _handle_reply_edit(chat_id, message, reply_msg)
    
    return {"ok": True}

async def _handle_command(chat_id: int, text: str, username: str) -> Dict[str, Any]:
    """Handle bot commands"""
    
    if text in ["/start", "/help"]:
        help_text = (
            f"🎨 *Welcome to Flux AI Bot, @{username}!*\n\n"
            "*🚀 Text Generation:* Send just text\n"
            "• `a majestic mountain at sunset`\n"
            "• `a cute cat wearing a hat`\n\n"
            "*📸 Image Editing:* Send photo + caption\n"
            "• Send image with caption\n"
            "• `make the sky more dramatic`\n\n"
            "*✨ Reply-to-Edit:* Reply to any generated image\n"
            "• Reply with edit instructions\n"
            "• `add more clouds to the sky`\n\n"
            "*Powered by Flux Kontext & Flux Pro APIs*"
        )
        await bot.send_message(chat_id, help_text, parse_mode="Markdown")
        return {"ok": True}
    
    # Unknown command
    await bot.send_message(
        chat_id, 
        "❓ Unknown command. Send /help for instructions.",
        parse_mode="Markdown"
    )
    return {"ok": True}

async def _handle_image_editing(chat_id: int, message: Dict[str, Any]) -> Dict[str, Any]:
    """Handle image editing with Flux Kontext"""
    
    caption = message["caption"].strip()
    photo = message["photo"][-1]  # Get highest resolution
    
    # Send processing message
    processing_msg = await bot.send_message(
        chat_id, 
        f"🎨 *Processing your image with AI...*\n\nEdit request: _{caption}_",
        parse_mode="Markdown"
    )
    
    try:
        # Get image URL and convert to base64
        img_url = await _tg_get_file_url(photo["file_id"])
        img_b64 = await _image_to_b64(img_url)
    except Exception as e:
        await bot.edit_message_text(
            f"❌ Could not download your image: {e}",
            chat_id=chat_id, 
            message_id=processing_msg.message_id
        )
        return {"ok": False, "error": str(e)}
    
    # Submit job to Kontext
    try:
        job = await _submit_kontext(caption, img_b64)
        print(f"Kontext API Response: {job}")
        
        request_id = job.get("id")
        polling_url = job.get("polling_url")
        
        if not polling_url or not request_id:
            raise RuntimeError(f"Missing required fields in API response")
        
        await bot.edit_message_text(
            "⏳ *Image submitted to AI. Processing...*",
            chat_id=chat_id, 
            message_id=processing_msg.message_id,
            parse_mode="Markdown"
        )
        
    except Exception as e:
        error_msg = str(e)
        print(f"Kontext API Error: {error_msg}")
        await bot.edit_message_text(
            f"❌ *AI processing error:* {error_msg}",
            chat_id=chat_id, 
            message_id=processing_msg.message_id,
            parse_mode="Markdown"
        )
        return {"ok": False, "error": error_msg}
    
    # Poll for result and handle response
    return await _handle_api_result(chat_id, processing_msg, polling_url, request_id, caption, "edit")

async def _handle_image_generation(chat_id: int, prompt: str) -> Dict[str, Any]:
    """Handle text-to-image generation with Flux Pro"""
    
    # Send processing message
    processing_msg = await bot.send_message(
        chat_id, 
        f"✨ *Generating new image with AI...*\n\nPrompt: _{prompt}_",
        parse_mode="Markdown"
    )
    
    # Submit job to Flux Pro
    try:
        job = await _submit_flux_pro(prompt)
        print(f"Flux Pro API Response: {job}")
        
        request_id = job.get("id")
        polling_url = job.get("polling_url")
        
        if not polling_url or not request_id:
            raise RuntimeError(f"Missing required fields in API response")
        
        await bot.edit_message_text(
            "⏳ *Request submitted to AI. Generating your image...*",
            chat_id=chat_id, 
            message_id=processing_msg.message_id,
            parse_mode="Markdown"
        )
        
    except Exception as e:
        error_msg = str(e)
        print(f"Flux Pro API Error: {error_msg}")
        await bot.edit_message_text(
            f"❌ *AI generation error:* {error_msg}",
            chat_id=chat_id, 
            message_id=processing_msg.message_id,
            parse_mode="Markdown"
        )
        return {"ok": False, "error": error_msg}
    
    # Poll for result and handle response
    return await _handle_api_result(chat_id, processing_msg, polling_url, request_id, prompt, "generate")

async def _handle_reply_edit(chat_id: int, message: Dict[str, Any], reply_msg: Dict[str, Any]) -> Dict[str, Any]:
    """Handle reply-to-edit functionality"""
    
    edit_request = message["text"].strip()
    original_photo = reply_msg["photo"][-1]  # Get highest resolution
    
    # Send processing message
    processing_msg = await bot.send_message(
        chat_id, 
        f"🎨 *Editing the image you replied to...*\n\nEdit request: _{edit_request}_",
        parse_mode="Markdown"
    )
    
    try:
        # Get image URL and convert to base64
        img_url = await _tg_get_file_url(original_photo["file_id"])
        img_b64 = await _image_to_b64(img_url)
    except Exception as e:
        await bot.edit_message_text(
            f"❌ Could not download the original image: {e}",
            chat_id=chat_id, 
            message_id=processing_msg.message_id
        )
        return {"ok": False, "error": str(e)}
    
    # Submit job to Kontext
    try:
        job = await _submit_kontext(edit_request, img_b64)
        print(f"Reply Edit - Kontext API Response: {job}")
        
        request_id = job.get("id")
        polling_url = job.get("polling_url")
        
        if not polling_url or not request_id:
            raise RuntimeError(f"Missing required fields in API response")
        
        await bot.edit_message_text(
            "⏳ *Reply edit submitted to AI. Processing...*",
            chat_id=chat_id, 
            message_id=processing_msg.message_id,
            parse_mode="Markdown"
        )
        
    except Exception as e:
        error_msg = str(e)
        print(f"Reply Edit - Kontext API Error: {error_msg}")
        await bot.edit_message_text(
            f"❌ *AI processing error:* {error_msg}",
            chat_id=chat_id, 
            message_id=processing_msg.message_id,
            parse_mode="Markdown"
        )
        return {"ok": False, "error": error_msg}
    
    # Poll for result and handle response
    return await _handle_api_result(chat_id, processing_msg, polling_url, request_id, edit_request, "reply_edit")

async def _handle_api_result(chat_id: int, processing_msg: Any, polling_url: str, request_id: str, user_prompt: str, action_type: str) -> Dict[str, Any]:
    """Poll for API result and send response"""
    
    # Poll for completion
    max_polls = 60
    result = None
    for poll_count in range(1, max_polls + 1):
        try:
            async with httpx.AsyncClient(timeout=30) as cl:
                poll_response = await cl.get(polling_url)
                poll_response.raise_for_status()
                result = poll_response.json()
                
                status = result.get("status", "pending").lower()
                print(f"Poll {poll_count}: Status = {status.title()}")
                
                if status == "ready":
                    break
                elif status in ["failed", "error"]:
                    error_detail = result.get("result", {}).get("error", "Unknown error")
                    await bot.edit_message_text(
                        f"❌ *AI processing failed:* {error_detail}",
                        chat_id=chat_id, 
                        message_id=processing_msg.message_id,
                        parse_mode="Markdown"
                    )
                    return {"ok": False, "error": error_detail}
                elif poll_count >= max_polls:
                    await bot.edit_message_text(
                        "⏰ *AI processing timed out. Please try again.*",
                        chat_id=chat_id, 
                        message_id=processing_msg.message_id,
                        parse_mode="Markdown"
                    )
                    return {"ok": False, "error": "Timeout"}
                else:
                    await asyncio.sleep(5)
                    
        except Exception as e:
            print(f"Polling error on attempt {poll_count}: {e}")
            if poll_count >= 3:
                await bot.edit_message_text(
                    f"❌ *Error checking AI status:* {e}",
                    chat_id=chat_id, 
                    message_id=processing_msg.message_id,
                    parse_mode="Markdown"
                )
                return {"ok": False, "error": str(e)}
            await asyncio.sleep(5)
    
    if result is None:
        await bot.edit_message_text(
            "❌ *No response from AI service*",
            chat_id=chat_id, 
            message_id=processing_msg.message_id,
            parse_mode="Markdown"
        )
        return {"ok": False, "error": "No response"}
    
    # Get result image
    result_data = result.get("result", {})
    image_url = result_data.get("sample")
    
    if not image_url:
        print(f"No image URL found. Result data: {result_data}")
        await bot.edit_message_text(
            "❌ *No image URL returned from AI.*",
            chat_id=chat_id, 
            message_id=processing_msg.message_id,
            parse_mode="Markdown"
        )
        return {"ok": False, "error": "No image URL"}
    
    try:
        image_bytes = await _download_bytes(image_url)
    except Exception as e:
        print(f"Failed to download image: {e}")
        await bot.edit_message_text(
            f"❌ *Could not download result:* {e}",
            chat_id=chat_id, 
            message_id=processing_msg.message_id,
            parse_mode="Markdown"
        )
        return {"ok": False, "error": str(e)}
    
    # Delete processing message
    try:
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
    
    # Database integration can be added later via API calls to web app
    # For now, bot works independently for image generation/editing

    return {"ok": True}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)