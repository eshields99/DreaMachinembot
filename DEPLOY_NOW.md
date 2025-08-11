# Deploy Your Bot in 3 Minutes - Exact Steps

## Railway Deployment (Easiest - Copy/Paste Steps)

### Step 1: Go to Railway
1. Open: https://railway.app
2. Click "Login with GitHub" 
3. Authorize Railway

### Step 2: Deploy
1. Click "New Project" 
2. Click "Deploy from GitHub repo"
3. Select this repository
4. Railway auto-detects Python and starts deploying

### Step 3: Add Your API Keys (Required)
Click on your deployed app → Settings → Environment Variables → Add these:

```
TG_BOT_TOKEN=8446882375:AAF_FBtWe5zwbHYmzGi3DAtPXE93DVTh6vE
BFL_API_KEY=7655f1e8-10b5-49c6-af17-fa9f80ef8718
TOGETHER_API_KEY=fea0c911520e1a5b4e5ca3da693014c9796e41876a6f0f7bac1220315b9678ad
FAL_API_KEY=8ad8e99d-8c1c-488f-82d9-b2b6f875b4b1:8e4608f89a09804978d9d46f58c9717c
PORT=5000
```

### Step 4: Done!
Your bot URL will be: https://your-app-name.railway.app
Test it: https://your-app-name.railway.app/ should return JSON health status

## Alternative: Render (If Railway doesn't work)

1. Go to: https://render.com
2. Login with GitHub
3. New → Web Service → Connect GitHub repo
4. Build Command: `pip install -e .`
5. Start Command: `python main.py`
6. Add same environment variables above
7. Deploy

## What Happens After Deployment
- Your bot starts automatically
- Webhook gets configured
- Users can interact with @your_bot_name on Telegram
- Bot generates AI images/videos as configured

## Verification
Test your deployed bot:
- Send any photo + text to your Telegram bot (image editing)
- Send just text for image generation  
- Send video prompts for Kling 2.1 video generation