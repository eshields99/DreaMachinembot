# Dream Machine Telegram Bot

AI-powered Telegram bot for image generation, editing, and video creation using advanced AI models.

## Features

- **Image Generation**: Create images from text prompts using Flux Pro 1.1
- **Image Editing**: Edit existing images with text prompts using Flux Kontext Pro
- **Video Generation**: Create videos from text using Kling 2.1
- **Image-to-Video**: Convert images to videos
- **Smart Model Selection**: Automatically chooses the best AI model for each task

## AI Models

- **Flux Pro 1.1**: Fast text-to-image generation
- **Flux Kontext Pro**: Advanced image editing
- **Flux Krea**: Realistic human/portrait generation
- **Kling 2.1**: High-quality video generation

## Quick Deploy

### Railway (Recommended)

1. Fork this repository
2. Go to [Railway](https://railway.app)
3. Create new project from GitHub repo
4. Add environment variables:
   ```
   TG_BOT_TOKEN=your_telegram_bot_token
   BFL_API_KEY=your_bfl_api_key
   TOGETHER_API_KEY=your_together_api_key
   FAL_API_KEY=your_fal_api_key
   PORT=5000
   ```

### Docker

```bash
docker build -t dream-bot .
docker run -p 5000:5000 -e TG_BOT_TOKEN=your_token dream-bot
```

## Usage

1. Send a text prompt to generate an image
2. Send a photo with caption to edit the image
3. Use video keywords (video, film, cinematic) to generate videos
4. Reply to generated images with edit prompts

## Tech Stack

- FastAPI (Python web framework)
- aiogram (Telegram Bot API)
- httpx (Async HTTP client)
- Multiple AI APIs (BFL, Together, Fal)