#!/usr/bin/env python3
"""Fallback bot using polling when webhook fails"""

import os
import asyncio
import httpx
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.filters import Command

# Import our existing handlers
import sys
sys.path.append('.')

BOT_TOKEN = os.getenv("TG_BOT_TOKEN")
bot = Bot(BOT_TOKEN)
dp = Dispatcher()

# Simple handlers for testing
@dp.message(Command("start", "help"))
async def send_help(message: Message):
    help_text = """🤖 *Dream Machine AI Bot*

I can help you create amazing content:

🎨 *Generate Images:*
Send any text prompt like: "beautiful sunset over mountains"

✂️ *Edit Images:*
Send a photo with caption describing changes

🎬 *Create Videos:*
Use words like "video", "cinematic", "animation"

💡 *Smart AI:*
• Flux Pro for general images  
• Flux Krea for realistic people
• Kling 2.1 for videos
• Auto-selects best model

Try: "professional headshot of a woman" or "cinematic video of a forest"
"""
    await message.answer(help_text, parse_mode="Markdown")

@dp.message(F.text)
async def handle_text_message(message: Message):
    text = message.text
    chat_id = message.chat.id
    user_id = str(message.from_user.id)
    first_name = message.from_user.first_name or "User"
    
    print(f"📝 Received text message: {text} from {first_name}")
    
    # Build complete message payload including reply information
    payload = {
        "message": {
            "message_id": message.message_id,
            "text": text,
            "chat": {"id": chat_id},
            "from": {"id": message.from_user.id, "first_name": first_name}
        }
    }
    
    # Check if this is a reply and include reply information
    if message.reply_to_message:
        reply_msg = message.reply_to_message
        print(f"🔄 REPLY DETECTED in polling bot! Replying to message ID: {reply_msg.message_id}")
        
        # Build reply_to_message data structure
        reply_data = {
            "message_id": reply_msg.message_id,
            "from": {
                "id": reply_msg.from_user.id,
                "is_bot": reply_msg.from_user.is_bot,
                "first_name": reply_msg.from_user.first_name
            },
            "date": int(reply_msg.date.timestamp()) if reply_msg.date else None
        }
        
        # Include photo information if the replied message has photos
        if reply_msg.photo:
            reply_data["photo"] = []
            for photo in reply_msg.photo:
                reply_data["photo"].append({
                    "file_id": photo.file_id,
                    "file_unique_id": photo.file_unique_id,
                    "width": photo.width,
                    "height": photo.height,
                    "file_size": photo.file_size
                })
            print(f"📸 Reply includes {len(reply_data['photo'])} photo sizes")
        
        # Include text/caption if replied message has text
        if reply_msg.text:
            reply_data["text"] = reply_msg.text
        if reply_msg.caption:
            reply_data["caption"] = reply_msg.caption
            
        payload["message"]["reply_to_message"] = reply_data
        print(f"✅ Reply data prepared, forwarding to main server...")
    
    # Send to main server via HTTP
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post("http://localhost:5000/webhook", json=payload)
            if response.status_code == 200:
                print(f"✅ Successfully forwarded to main server")
            else:
                print(f"⚠️ Server response: {response.status_code}")
                await message.answer("⚠️ Processing your request...")
                
    except Exception as e:
        print(f"❌ Error forwarding to server: {e}")
        await message.answer(f"❌ Sorry, there was an error processing your message: {e}")

async def main():
    print("🚀 Starting fallback bot with polling...")
    print("📡 Will forward messages to main server at localhost:5000")
    
    # Delete webhook to enable polling
    await bot.delete_webhook()
    await asyncio.sleep(1)
    
    # Start polling
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())