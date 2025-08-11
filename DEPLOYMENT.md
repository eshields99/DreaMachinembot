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

### Troubleshooting

If deployment fails with health check errors:
1. Verify the root endpoint responds with 200 OK
2. Check environment variables are properly set
3. Ensure single-port configuration (port 5000)
4. Review Cloud Run logs for detailed error information