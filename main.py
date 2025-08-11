import os, io, base64, asyncio, json, time
from typing import Any, Dict
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from aiogram import Bot
from aiogram.types import BufferedInputFile
import fal_client

# Database integration - use HTTP requests to web app API
try:
    import requests
    # Test web app connectivity
    response = requests.get(f"http://localhost:3000/api/test", timeout=5)
    DATABASE_ENABLED = response.status_code == 200
    print("✅ Database connection available" if DATABASE_ENABLED else "⚠️ Database not available, running without user tracking")
except Exception as e:
    DATABASE_ENABLED = False
    print(f"⚠️ Database not available: {e}, running without user tracking")

# ====== CONFIG ======
BOT_TOKEN = os.getenv("TG_BOT_TOKEN", "8446882375:AAF_FBtWe5zwbHYmzGi3DAtPXE93DVTh6vE")
BFL_API_KEY = os.getenv("BFL_API_KEY", "7655f1e8-10b5-49c6-af17-fa9f80ef8718")
TOGETHER_API_KEY = os.getenv("TOGETHER_API_KEY", "fea0c911520e1a5b4e5ca3da693014c9796e41876a6f0f7bac1220315b9678ad")
FAL_API_KEY = os.getenv("FAL_API_KEY", "8ad8e99d-8c1c-488f-82d9-b2b6f875b4b1:8e4608f89a09804978d9d46f58c9717c")
# Endpoint kept configurable in case BFL changes names/paths:
KONTEXT_ENDPOINT = os.getenv("KONTEXT_ENDPOINT", "https://api.bfl.ai/v1/flux-kontext-pro")
FLUX_PRO_ENDPOINT = os.getenv("FLUX_PRO_ENDPOINT", "https://api.bfl.ai/v1/flux-pro-1.1")
TOGETHER_ENDPOINT = os.getenv("TOGETHER_ENDPOINT", "https://api.together.xyz/v1/images/generations")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "magic-door-42")
WEBAPP_URL = os.getenv("WEBAPP_URL", "http://localhost:3000")

if not BOT_TOKEN:
    raise RuntimeError("Missing TG_BOT_TOKEN in environment")
if not BFL_API_KEY:
    raise RuntimeError("Missing BFL_API_KEY in environment")
if not TOGETHER_API_KEY:
    raise RuntimeError("Missing TOGETHER_API_KEY in environment")
if not FAL_API_KEY:
    raise RuntimeError("Missing FAL_API_KEY in environment")

bot = Bot(BOT_TOKEN)
app = FastAPI(title="Flux Kontext Telegram Bot", description="AI-powered image editing bot")

# Set Fal AI key for Kling 2.1 video generation  
os.environ["FAL_KEY"] = FAL_API_KEY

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

async def _get_or_create_user(telegram_id: str, first_name: str = None, last_name: str = None):
    """Get or create user by Telegram ID and return user ID"""
    if not DATABASE_ENABLED:
        return None
        
    try:
        # Use web app API for user management
        user_data = {
            "telegram_id": telegram_id,
            "first_name": first_name or "",
            "last_name": last_name or "",
        }
        response = requests.post(f"{WEBAPP_URL}/api/users", json=user_data, timeout=5)
        if response.status_code in [200, 201]:
            user = response.json()
            print(f"User ready: {user.get('id')} for Telegram ID: {telegram_id}")
            return user.get('id')
        else:
            print(f"Failed to get/create user: {response.status_code}")
            return None
    except Exception as e:
        print(f"Error getting/creating user: {e}")
        return None

async def _save_artwork(user_id: str, prompt: str, image_url: str, artwork_type: str, telegram_message_id: str = None):
    """Save artwork to database"""
    if not DATABASE_ENABLED or not user_id:
        return None
        
    try:
        artwork_data = {
            "user_id": user_id,
            "prompt": prompt,
            "image_url": image_url,
            "type": artwork_type,
            "telegram_message_id": telegram_message_id,
        }
        response = requests.post(f"{WEBAPP_URL}/api/artworks", json=artwork_data, timeout=5)
        if response.status_code == 201:
            artwork = response.json()
            print(f"Saved artwork: {artwork.get('id')} for user: {user_id}")
            return artwork
        else:
            print(f"Failed to save artwork: {response.status_code}")
            return None
    except Exception as e:
        print(f"Error saving artwork: {e}")
        return None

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

async def _submit_krea_model(prompt: str) -> Dict[str, Any]:
    """Submit text-to-image generation job to Flux Krea model via Together AI for realistic people/faces"""
    print(f"Submitting to Krea model: {prompt}")  # Debug logging
    payload = {
        "model": "black-forest-labs/FLUX.1-krea-dev",
        "prompt": prompt
    }
    headers = {"Authorization": f"Bearer {TOGETHER_API_KEY}", "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=120) as cl:
        try:
            r = await cl.post(TOGETHER_ENDPOINT, headers=headers, json=payload)
            r.raise_for_status()
            response_data = r.json()
            print(f"Krea model response: {response_data}")  # Debug logging
            # Convert Together AI response format to match BFL format
            if "data" in response_data and len(response_data["data"]) > 0:
                image_url = response_data["data"][0].get("url")
                if image_url:
                    return {"status": "Ready", "result": {"sample": image_url}}
            return {"status": "Error", "error": "No image generated"}
        except Exception as e:
            print(f"Krea model error: {e}")  # Debug logging
            return {"status": "Error", "error": str(e)}

def _should_use_krea_model(prompt: str) -> bool:
    """Determine if prompt should use Krea model for realistic human generation"""
    prompt_lower = prompt.lower()
    
    # Keywords that indicate human/face generation
    human_keywords = [
        "person", "people", "human", "man", "woman", "boy", "girl", "child", "baby",
        "face", "portrait", "headshot", "selfie", "profile", "facial", "eyes", "smile",
        "body", "figure", "silhouette", "torso", "hands", "skin", "hair", "beard",
        "family", "couple", "group", "crowd", "actor", "model", "celebrity",
        "professional photo", "photoshoot", "studio portrait"
    ]
    
    # Keywords that indicate realistic style
    realistic_keywords = [
        "realistic", "photorealistic", "hyper realistic", "hyper real", "lifelike",
        "real photo", "photograph", "photography", "candid", "natural", "authentic",
        "cinematic", "professional", "high resolution", "detailed", "sharp"
    ]
    
    # Check for human-related keywords
    has_human_keywords = any(keyword in prompt_lower for keyword in human_keywords)
    
    # Check for realistic style keywords
    has_realistic_keywords = any(keyword in prompt_lower for keyword in realistic_keywords)
    
    # Use Krea if prompt mentions humans OR if it asks for realistic style
    return has_human_keywords or has_realistic_keywords

def _should_use_kling_model(prompt: str) -> bool:
    """Determine if prompt should use Kling 2.1 model for video generation"""
    prompt_lower = prompt.lower()
    
    # Keywords that indicate video generation
    video_keywords = [
        "video", "videos", "clip", "clips", "footage", "film", "movie", "cinematic",
        "generate video", "create video", "make video", "video of", "moving", "motion",
        "animation", "animate", "sequence", "scene", "action", "time-lapse", "slow motion",
        "video generation", "video creation", "movie scene", "short film", "camera movement",
        "pan", "zoom", "tracking shot", "dolly", "crane shot", "steadicam"
    ]
    
    return any(keyword in prompt_lower for keyword in video_keywords)

def _should_use_image_to_video(prompt: str) -> bool:
    """Determine if prompt should convert image to video using Kling 2.1"""
    prompt_lower = prompt.lower()
    
    # Check for video-related keywords in replies to images
    video_indicators = ["video", "animate", "animation", "motion", "move", "moving"]
    conversion_indicators = ["make", "turn", "convert", "create", "generate", "bring"]
    
    # If prompt contains both video and conversion indicators, it's likely image-to-video
    has_video = any(vid in prompt_lower for vid in video_indicators)
    has_conversion = any(conv in prompt_lower for conv in conversion_indicators)
    
    # Also check for specific phrases
    specific_phrases = [
        "into a video", "into video", "to video", "as a video", "video version",
        "animate this", "animate it", "make this move", "add motion", "add movement",
        "bring to life", "bring this to life", "make it alive", "make it come alive"
    ]
    
    has_specific_phrase = any(phrase in prompt_lower for phrase in specific_phrases)
    
    return (has_video and has_conversion) or has_specific_phrase

async def _submit_kling_video(prompt: str) -> Dict[str, Any]:
    """Submit video generation job to Kling 2.1 model via Fal AI"""
    try:
        print(f"Submitting Kling 2.1 request: {prompt}")
        
        # Submit job to Kling 2.1 via Fal AI
        handler = await asyncio.to_thread(
            fal_client.submit,
            "fal-ai/kling-video/v2.1/master/text-to-video",
            arguments={
                "prompt": prompt,
                "aspect_ratio": "16:9",
                "duration": 5  # 5 second video (integer, not string)
            }
        )
        
        print(f"Kling 2.1 job submitted: {handler.request_id}")
        
        # Wait for completion
        result = await asyncio.to_thread(handler.get)
        
        print(f"Kling 2.1 result: {result}")
        
        # Check if video was generated successfully
        if result and "video" in result and "url" in result["video"]:
            video_url = result["video"]["url"]
            return {"status": "Ready", "video_url": video_url}
        else:
            return {"status": "Error", "error": "No video generated"}
            
    except Exception as e:
        print(f"Kling 2.1 API Error: {e}")
        return {"status": "Error", "error": str(e)}

async def _submit_kling_image_to_video(prompt: str, image_url: str) -> Dict[str, Any]:
    """Submit image-to-video generation job to Kling 2.1 model via Fal AI"""
    try:
        print(f"Submitting Kling 2.1 image-to-video request: {prompt}")
        print(f"Image URL: {image_url}")
        
        # Submit job to Kling 2.1 image-to-video via Fal AI
        handler = await asyncio.to_thread(
            fal_client.submit,
            "fal-ai/kling-video/v2.1/master/image-to-video",
            arguments={
                "prompt": prompt,
                "image_url": image_url,
                "aspect_ratio": "16:9",
                "duration": 5,  # 5 second video
                "cfg_scale": 0.5  # Default CFG scale for image-to-video
            }
        )
        
        print(f"Kling 2.1 image-to-video job submitted: {handler.request_id}")
        
        # Wait for completion with timeout
        print("Waiting for Kling 2.1 image-to-video completion...")
        result = await asyncio.wait_for(
            asyncio.to_thread(handler.get),
            timeout=180  # 3 minute timeout
        )
        
        print(f"Kling 2.1 image-to-video result: {result}")
        
        # Check if video was generated successfully
        if result and "video" in result and "url" in result["video"]:
            video_url = result["video"]["url"]
            return {"status": "Ready", "video_url": video_url}
        else:
            return {"status": "Error", "error": "No video generated"}
            
    except asyncio.TimeoutError:
        print("Kling 2.1 image-to-video timed out after 3 minutes")
        return {"status": "Error", "error": "Video generation timed out"}
    except Exception as e:
        print(f"Kling 2.1 image-to-video API Error: {e}")
        import traceback
        print(f"Full traceback: {traceback.format_exc()}")
        return {"status": "Error", "error": str(e)}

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
    
    try:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "bot_info": bot_info,
            "webhook_info": webhook_info,
            "webhook_secret": WEBHOOK_SECRET,
            "base_url": str(request.base_url).rstrip("/")
        })
    except Exception as e:
        return {
            "status": "FastAPI running", 
            "error": f"Template error: {e}", 
            "bot_info": bot_info,
            "webhook_info": webhook_info,
            "routes": ["/", "/webhook", "/health", "/test-webhook"]
        }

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

@app.post("/webhook")
async def telegram_webhook(request: Request):
    """Handle incoming Telegram webhook updates"""
    print("📨 Webhook received!")
    try:
        update = await request.json()
        print(f"📝 Update: {update}")
    except Exception as e:
        print(f"❌ JSON parse error: {e}")
        return JSONResponse({"ok": False, "error": f"Invalid JSON: {e}"}, status_code=400)
    
    message = update.get("message") or {}
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    message_id = message.get("message_id")
    
    # Extract user information for database tracking
    from_user = message.get("from") or {}
    telegram_id = str(from_user.get("id")) if from_user.get("id") else None
    first_name = from_user.get("first_name")
    last_name = from_user.get("last_name")
    
    # Get or create user in database
    user_id = None
    if telegram_id:
        user_id = await _get_or_create_user(telegram_id, first_name, last_name)
    
    # Prevent processing duplicate messages
    if message_id and message_id in processed_messages:
        return {"ok": True}
    if message_id:
        processed_messages.add(message_id)
        # Keep only last 1000 message IDs to prevent memory bloat
        if len(processed_messages) > 1000:
            processed_messages.clear()
    
    # Handle start command
    text = message.get("text", "").strip().lower()
    print(f"💬 Message text: {text}")
    if text in ["/start", "/help"]:
        if chat_id:
            print(f"📤 Sending help to chat_id: {chat_id}")
            help_text = (
                "🎨 *AI Image & Video Bot - Multi-Model*\n\n"
                "📸 *Image Editing*: Send a photo with caption\n"
                "• 'make the sky more dramatic'\n"
                "• 'change hair color to blonde'\n"
                "• 'add sunglasses'\n\n"
                "✨ *Image Generation*: Send just text\n"
                "• 'a majestic mountain at sunset'\n"
                "• 'a cute cat wearing a hat'\n"
                "• 'realistic portrait of a person'\n"
                "• 'cyberpunk city at night'\n\n"
                "🎬 *Video Generation*: Include 'video' in text\n"
                "• 'generate video of a golden retriever playing'\n"
                "• 'cinematic video of city at night'\n"
                "• 'time-lapse video of sunrise'\n\n"
                "🎞️ *Image to Video*: Reply to images with video prompts\n"
                "• Reply: 'turn this into a video'\n"
                "• Reply: 'animate this image'\n"
                "• Reply: 'make this move'\n"
                "• Reply: 'add motion to this'\n\n"
                "🎭 *Smart Model Selection*:\n"
                "• Video requests → Kling 2.1 (via Fal AI)\n"
                "• Image-to-video → Kling 2.1 Image-to-Video\n"
                "• Realistic humans/faces → Flux Krea\n"
                "• Image editing → Flux Kontext\n"
                "• Everything else → Flux Pro\n\n"
                "💬 *Reply to Edit*: Reply to any generated image\n"
                "• Reply: 'make this more colorful' (image edit)\n"
                "• Reply: 'turn this into a video' (image-to-video)\n\n"
                "The bot intelligently routes your request to the best AI model!"
            )
            try:
                await bot.send_message(chat_id, help_text, parse_mode="Markdown")
                print("✅ Help message sent successfully")
            except Exception as e:
                print(f"❌ Error sending help: {e}")
        return {"ok": True}
    
    # Check if this is a reply to a bot message with an image
    reply_to_message = message.get("reply_to_message")
    if reply_to_message:
        reply_text = (message.get("text") or "").strip()
        if reply_text:
            print(f"🔄 Reply detected! Text: '{reply_text}'")  # Debug logging
            # Check if replied message is from our bot and has a photo
            replied_from = reply_to_message.get("from", {})
            replied_photos = reply_to_message.get("photo") or []
            
            print(f"🔍 Replied message from bot: {replied_from.get('is_bot')}, has photos: {bool(replied_photos)}")  # Debug logging
            
            if replied_from.get("is_bot") and replied_photos and chat_id:
                print(f"✅ Routing reply to image editing: '{reply_text}'")  # Debug logging
                # This is a reply to a bot-generated image - edit it!
                return await _handle_reply_edit(chat_id, replied_photos, reply_text, user_id)
            elif replied_from.get("is_bot") and chat_id:
                # Reply to bot message without photo - could be other content
                print(f"⚠️ Reply to bot message without photo")  # Debug logging
    
    # Check if message has photos or just text
    photos = message.get("photo") or []
    caption = (message.get("caption") or "").strip()
    text_only = (message.get("text") or "").strip()
    
    # Route 1: Photo with caption = Image Editing (Flux Kontext)
    if photos and caption:
        if chat_id:
            return await _handle_image_editing(chat_id, photos, caption, user_id)
        return {"ok": True}
    
    # Route 2: Just text = Check if video or image generation
    elif text_only and not photos:
        if chat_id:
            print(f"Text-only message received: '{text_only}'")  # Debug logging
            # Check if user wants video generation
            if _should_use_kling_model(text_only):
                print("Routing to video generation")  # Debug logging
                return await _handle_video_generation(chat_id, text_only, user_id)
            else:
                print("Routing to image generation")  # Debug logging
                return await _handle_image_generation(chat_id, text_only, user_id)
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

async def _handle_reply_edit(chat_id: int, photos: list, edit_prompt: str, user_id: str = None) -> Dict[str, Any]:
    """Handle editing a generated image via reply or converting to video"""
    
    # Check if user wants to convert image to video
    if _should_use_image_to_video(edit_prompt):
        return await _handle_image_to_video(chat_id, photos, edit_prompt, user_id)
    
    # Otherwise, proceed with normal image editing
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
    return await _handle_api_result(chat_id, processing_msg, polling_url, request_id, edit_prompt, "reply_edit", user_id)

async def _handle_image_to_video(chat_id: int, photos: list, prompt: str, user_id: str = None) -> Dict[str, Any]:
    """Handle converting an image to video using Kling 2.1"""
    
    # Send processing message
    processing_msg = None
    if chat_id:
        processing_msg = await bot.send_message(
            chat_id, 
            "🎬 Converting your image to video with Kling 2.1...\n"
            f"Video prompt: _{prompt}_", 
            parse_mode="Markdown"
        )
    
    # Get highest-res photo from the replied message
    file_id = photos[-1]["file_id"]
    try:
        file_url = await _tg_get_file_url(file_id)
    except Exception as e:
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ Could not download the image: {e}",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": False, "error": str(e)}
    
    # Submit job to Kling 2.1 image-to-video
    try:
        result = await _submit_kling_image_to_video(prompt, file_url)
        print(f"Image-to-Video - Kling 2.1 API Response: {result}")  # Debug logging
        
        if result.get("status") == "Ready" and result.get("video_url"):
            video_url = result["video_url"]
            
            # Update processing message
            if chat_id and processing_msg:
                await bot.edit_message_text(
                    text="✅ Video generated successfully with Kling 2.1! Sending...",
                    chat_id=chat_id,
                    message_id=processing_msg.message_id
                )
            
            # Download and send video
            try:
                # Update processing message to show download progress
                if chat_id and processing_msg:
                    await bot.edit_message_text(
                        text="📥 Downloading video file...",
                        chat_id=chat_id,
                        message_id=processing_msg.message_id
                    )
                
                # Download video with extended timeout for large files
                print(f"Downloading video from: {video_url}")
                async with httpx.AsyncClient(timeout=300) as client:  # 5 minute timeout
                    response = await client.get(video_url)
                    response.raise_for_status()
                    video_data = response.content
                
                print(f"Video downloaded, size: {len(video_data)} bytes")
                
                # Update processing message to show sending progress
                if chat_id and processing_msg:
                    await bot.edit_message_text(
                        text="📤 Sending video...",
                        chat_id=chat_id,
                        message_id=processing_msg.message_id
                    )
                
                video_file = BufferedInputFile(video_data, filename="kling_video.mp4")
                
                if chat_id:
                    await bot.send_video(
                        chat_id, 
                        video_file,
                        caption=f"🎬 *Video generated from your image with Kling 2.1*\n\n"
                               f"Prompt: _{prompt}_",
                        parse_mode="Markdown"
                    )
                
                print("Video sent successfully!")
                
                # Delete processing message
                if processing_msg:
                    try:
                        await bot.delete_message(chat_id, processing_msg.message_id)
                    except:
                        pass  # Message might already be deleted
                        
                return {"ok": True}
            
            except Exception as e:
                error_msg = f"Could not send video: {e}"
                print(f"Video sending error: {error_msg}")
                if chat_id and processing_msg:
                    await bot.edit_message_text(
                        text=f"❌ {error_msg}\n\n🔗 Direct link: {video_url}",
                        chat_id=chat_id,
                        message_id=processing_msg.message_id
                    )
                return {"ok": False, "error": error_msg}
        
        else:
            error_msg = result.get("error", "Unknown error during video generation")
            if chat_id and processing_msg:
                await bot.edit_message_text(
                    text=f"❌ Kling 2.1 video generation failed: {error_msg}",
                    chat_id=chat_id,
                    message_id=processing_msg.message_id
                )
            return {"ok": False, "error": error_msg}
            
    except Exception as e:
        error_msg = str(e)
        print(f"Image-to-Video - Kling 2.1 API Error: {error_msg}")  # Debug logging
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ Kling 2.1 API error: {error_msg}",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": False, "error": error_msg}

async def _handle_image_editing(chat_id: int, photos: list, caption: str, user_id: str = None) -> Dict[str, Any]:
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

async def _handle_image_generation(chat_id: int, prompt: str, user_id: str = None) -> Dict[str, Any]:
    """Handle text-to-image generation with intelligent model selection"""
    
    # Determine which model to use based on prompt content
    use_krea = _should_use_krea_model(prompt)
    model_name = "Flux Krea (Realistic)" if use_krea else "Flux Pro"
    
    # Send processing message
    processing_msg = None
    if chat_id:
        processing_msg = await bot.send_message(
            chat_id, 
            f"✨ Generating image with {model_name}...\n"
            f"Prompt: _{prompt}_", 
            parse_mode="Markdown"
        )
    
    # Submit job to appropriate model
    try:
        if use_krea:
            job = await _submit_krea_model(prompt)
            print(f"Krea Model API Response: {job}")  # Debug logging
            
            # For Together AI (Krea), we get immediate result
            if job.get("status") == "Ready":
                # Send the generated image immediately
                image_url = job.get("result", {}).get("sample")
                if image_url and chat_id:
                    if processing_msg:
                        await bot.delete_message(chat_id, processing_msg.message_id)
                    
                    # Download and send image
                    try:
                        print(f"Downloading image from Krea: {image_url}")
                        image_data = await _download_bytes(image_url)
                        print(f"Image downloaded, size: {len(image_data)} bytes")
                        
                        await bot.send_photo(
                            chat_id,
                            BufferedInputFile(image_data, filename="krea_generated.jpg"),
                            caption=f"🎨 Generated with Flux Krea\n\n_{prompt}_",
                            parse_mode="Markdown"
                        )
                        print("Krea image sent successfully!")
                        return {"ok": True}
                    except Exception as e:
                        error_msg = f"Error sending Krea image: {e}"
                        print(error_msg)
                        if processing_msg:
                            await bot.edit_message_text(
                                text=f"❌ {error_msg}",
                                chat_id=chat_id,
                                message_id=processing_msg.message_id
                            )
                        else:
                            await bot.send_message(chat_id, f"❌ {error_msg}")
                        return {"ok": False, "error": str(e)}
                else:
                    raise RuntimeError("No image URL in Krea response")
            else:
                raise RuntimeError(f"Krea model failed: {job.get('error', 'Unknown error')}")
        else:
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
            
            # Poll for result and handle response
            return await _handle_api_result(chat_id, processing_msg, polling_url, request_id, prompt, "generate")
            
    except Exception as e:
        error_msg = str(e)
        print(f"{model_name} API Error: {error_msg}")  # Debug logging
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ {model_name} API error: {error_msg}",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": False, "error": error_msg}

async def _handle_api_result(chat_id: int, processing_msg, polling_url: str, request_id: str, user_prompt: str, action_type: str, user_id: str = None) -> Dict[str, Any]:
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
        
        # Save artwork to database if user tracking is available
        if user_id and DATABASE_ENABLED:
            try:
                artwork_data = {
                    "user_id": user_id,
                    "prompt": user_prompt,
                    "image_url": result_image_url,
                    "type": artwork_type,
                    "telegram_message_id": str(message.message_id) if message else None
                }
                response = requests.post(f"{WEBAPP_URL}/api/artworks", json=artwork_data, timeout=5)
                if response.status_code == 201:
                    print(f"✅ Artwork saved for user {user_id}")
                else:
                    print(f"⚠️ Failed to save artwork: {response.status_code}")
            except Exception as e:
                print(f"⚠️ Database save error: {e}")
    
    return {"ok": True}

async def _handle_video_generation(chat_id: int, prompt: str, user_id: str = None) -> Dict[str, Any]:
    """Handle video generation with Kling 2.1 via Fal AI"""
    
    # Send processing message
    processing_msg = None
    if chat_id:
        processing_msg = await bot.send_message(
            chat_id, 
            f"🎬 Generating video with Kling 2.1...\n"
            f"Prompt: _{prompt}_\n\n"
            f"⏳ This may take 1-3 minutes. Please wait...", 
            parse_mode="Markdown"
        )
    
    # Submit job to Kling 2.1
    try:
        result = await _submit_kling_video(prompt)
        print(f"Kling 2.1 API Response: {result}")  # Debug logging
        
        if result.get("status") == "Ready":
            video_url = result.get("video_url")
            if video_url:
                # Download and send the generated video
                if chat_id:
                    if processing_msg:
                        await bot.delete_message(chat_id, processing_msg.message_id)
                    
                    try:
                        # Download video from URL
                        video_data = await _download_bytes(video_url)
                        await bot.send_video(
                            chat_id,
                            BufferedInputFile(video_data, filename="kling_video.mp4"),
                            caption=f"🎬 Generated with Kling 2.1\n\n_{prompt}_",
                            parse_mode="Markdown"
                        )
                        return {"ok": True}
                        
                    except Exception as e:
                        await bot.send_message(chat_id, f"❌ Error sending video: {e}")
                        return {"ok": False, "error": str(e)}
                else:
                    return {"ok": False, "error": "No video URL received"}
            else:
                raise RuntimeError("No video URL in response")
            
        else:
            error_msg = result.get("error", "Unknown error")
            raise RuntimeError(f"Kling 2.1 generation failed: {error_msg}")
            
    except Exception as e:
        error_msg = str(e)
        print(f"Kling 2.1 API Error: {error_msg}")  # Debug logging
        if chat_id and processing_msg:
            await bot.edit_message_text(
                text=f"❌ Video generation error: {error_msg}\n\n"
                     f"Try with a simpler prompt or try again later.",
                chat_id=chat_id,
                message_id=processing_msg.message_id
            )
        return {"ok": False, "error": error_msg}

@app.get("/test-webhook")
async def test_webhook():
    """Test endpoint to verify server is running"""
    return {"status": "Server is running", "webhook_path": "/webhook", "routes": ["GET /", "POST /webhook", "GET /test-webhook"]}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 5000))
    print(f"🚀 Starting FastAPI server on port {port}")
    print(f"🌐 Webhook URL: https://5000-01j4v20b1vj8yqrqh1py3nt8w2.replit.app/webhook")
    uvicorn.run(app, host="0.0.0.0", port=port, log_level="info")
