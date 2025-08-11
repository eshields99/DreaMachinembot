#!/usr/bin/env python3
"""
Deployment entry point for the Dream Machine Telegram Bot.
This script is optimized for Cloud Run deployment with single-port configuration.
"""
import os
import uvicorn
from main import app

if __name__ == "__main__":
    # Cloud Run provides PORT environment variable
    port = int(os.getenv("PORT", 5000))
    
    # Configure for production deployment
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=port,
        workers=1,  # Single worker for Cloud Run
        access_log=True,
        log_level="info"
    )