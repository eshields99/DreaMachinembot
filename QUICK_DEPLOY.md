# Deploy Your Telegram Bot - 3 Easy Options

## Option 1: Railway (Recommended - Free)

**Step 1:** Go to https://railway.app
**Step 2:** Click "Login with GitHub" 
**Step 3:** Click "New Project" → "Deploy from GitHub repo"
**Step 4:** Select your repository
**Step 5:** Add environment variables:
- `TG_BOT_TOKEN` = `8446882375:AAF_FBtWe5zwbHYmzGi3DAtPXE93DVTh6vE`
- `BFL_API_KEY` = `7655f1e8-10b5-49c6-af17-fa9f80ef8718`
- `TOGETHER_API_KEY` = `fea0c911520e1a5b4e5ca3da693014c9796e41876a6f0f7bac1220315b9678ad`
- `FAL_API_KEY` = `8ad8e99d-8c1c-488f-82d9-b2b6f875b4b1:8e4608f89a09804978d9d46f58c9717c`
- `PORT` = `5000`

**Done!** Your bot will be live at `https://your-app.railway.app`

## Option 2: Render (Also Free)

**Step 1:** Go to https://render.com
**Step 2:** Login with GitHub
**Step 3:** "New" → "Web Service" → Connect your repo
**Step 4:** Settings:
- Build Command: `pip install -e .`
- Start Command: `python main.py`
- Add same environment variables as above

## Option 3: Direct Docker (If you have Docker)

```bash
docker build -t dream-bot .
docker run -p 5000:5000 \
  -e TG_BOT_TOKEN=8446882375:AAF_FBtWe5zwbHYmzGi3DAtPXE93DVTh6vE \
  -e BFL_API_KEY=7655f1e8-10b5-49c6-af17-fa9f80ef8718 \
  -e TOGETHER_API_KEY=fea0c911520e1a5b4e5ca3da693014c9796e41876a6f0f7bac1220315b9678ad \
  -e FAL_API_KEY=8ad8e99d-8c1c-488f-82d9-b2b6f875b4b1:8e4608f89a09804978d9d46f58c9717c \
  dream-bot
```

## What Your Bot Does After Deployment

✅ **Image Editing:** Send photo + text prompt to edit images
✅ **Image Generation:** Send text prompt to generate new images
✅ **Video Generation:** Send video prompts for Kling 2.1 videos
✅ **Image-to-Video:** Reply to images with "make this a video"

**Test after deployment:** Send a message to your bot on Telegram!