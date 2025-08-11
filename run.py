#!/usr/bin/env python3
"""
Main run script for Replit deployment.
This ensures compatibility with Replit's deployment system.
"""
import os

if __name__ == "__main__":
    # Import and run the main application
    from main import app
    import uvicorn
    
    port = int(os.getenv("PORT", 5000))
    uvicorn.run(app, host="0.0.0.0", port=port)