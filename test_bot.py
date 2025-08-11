#!/usr/bin/env python3
"""Test bot polling to verify bot logic is working"""

import os
import asyncio
import requests
from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import Command
from aiogram import F

BOT_TOKEN = os.getenv("TG_BOT_TOKEN")
bot = Bot(BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def send_start(message: Message):
    await message.answer("🤖 Bot is working! Send me a message to test.")

@dp.message(F.text)
async def handle_text(message: Message):
    await message.answer(f"✅ Received: {message.text}")
    print(f"✅ Bot successfully handled message: {message.text}")

async def main():
    print("🚀 Testing bot with polling...")
    try:
        # Get pending updates first
        response = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates")
        updates = response.json().get("result", [])
        if updates:
            print(f"📨 Found {len(updates)} pending updates")
            # Process them
            for update in updates[-3:]:  # Process last 3
                if "message" in update:
                    msg_text = update["message"].get("text", "")
                    chat_id = update["message"]["chat"]["id"]
                    print(f"📝 Processing: {msg_text}")
                    # Send response manually
                    requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", 
                                json={"chat_id": chat_id, "text": f"✅ Bot working! Received: {msg_text}"})
        
        await dp.start_polling(bot, timeout=20)
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())