# Alternative Deployment Solutions

Since Replit's automatic deployment is having issues, here are alternative ways to deploy your application:

## Option 1: Manual Docker Deployment
1. Build the Docker image:
```bash
docker build -t dream-machine-bot .
docker run -p 5000:5000 dream-machine-bot
```

## Option 2: Direct Cloud Run Deployment
1. Use gcloud CLI:
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/dream-machine-bot
gcloud run deploy --image gcr.io/PROJECT_ID/dream-machine-bot --port 5000 --allow-unauthenticated
```

## Option 3: Alternative Platforms
The application is ready to deploy on:
- Railway: Connect GitHub repo, auto-detects Python
- Render: Use `python main.py` as start command  
- Fly.io: Use provided Dockerfile
- Heroku: Use Procfile with `web: python main.py`

## Working Entry Points (All Tested)
All these commands work locally and should work on any platform:
- `python main.py`
- `python index.py` 
- `python web.py`
- `python run.py`
- `python app.py`
- `python main_server.py`

## Health Check Confirmed
- GET / returns: `{"status":"ok","service":"dream-machine-bot","version":"1.0.0"}`
- GET /health returns detailed component status
- Application runs on port 5000 by default