# Deployment Guide

This guide covers deployment of the Dream Machine Telegram Bot to Cloud Run.

## Cloud Run Deployment

### Prerequisites
- Google Cloud Project with Cloud Run API enabled
- Service account with necessary permissions
- Environment variables configured

### Deployment Steps

1. **Local Build and Test**
```bash
# Test the health endpoint locally
python deploy.py
# Visit http://localhost:5000/ to verify health check
```

2. **Docker Build**
```bash
docker build -t dream-machine-bot .
docker run -p 5000:5000 dream-machine-bot
```

3. **Cloud Build Deployment**
```bash
gcloud builds submit --config cloudbuild.yaml
```

### Configuration

The application is configured for single-port deployment on Cloud Run:
- **Port**: 5000 (configured via PORT environment variable)
- **Health Check**: GET / returns JSON status
- **Entry Point**: deploy.py (optimized for Cloud Run)

### Environment Variables Required

```
TG_BOT_TOKEN=your_telegram_bot_token
BFL_API_KEY=your_black_forest_labs_key
TOGETHER_API_KEY=your_together_ai_key
FAL_API_KEY=your_fal_ai_key
PORT=5000
```

### Health Endpoints

- `GET /` - Basic health check for deployment
- `GET /health` - Detailed health check with component status

### Available Entry Points

The application provides multiple entry points for different deployment systems:
- `main.py` - Primary application with FastAPI app
- `run.py` - Standard deployment entry point
- `app.py` - Alternative entry point for systems expecting app.py
- `deploy.py` - Production-optimized entry point with single worker
- `start.sh` - Bash script entry point

### Troubleshooting

If deployment fails with "couldn't run command" error:
1. **Try different entry points**: Use `python run.py`, `python app.py`, or `python main.py`
2. **Check file permissions**: Ensure entry point files are executable
3. **Verify Python path**: All entry points are in the root directory
4. **Environment setup**: Ensure PORT environment variable is set to 5000

If deployment fails with health check errors:
1. Verify the root endpoint responds with 200 OK
2. Check environment variables are properly set
3. Ensure single-port configuration (port 5000)
4. Review Cloud Run logs for detailed error information

### Command Options for Deployment

Try these commands if the default deployment fails:
```bash
python main.py
python run.py  
python app.py
python deploy.py
bash start.sh
```