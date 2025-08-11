#!/usr/bin/env python3
"""
Minimal server entry point specifically for deployment systems
"""
import os
import uvicorn

def create_app():
    """Import and return the FastAPI app"""
    from main import app
    return app

if __name__ == "__main__":
    app = create_app()
    port = int(os.getenv("PORT", 5000))
    uvicorn.run(app, host="0.0.0.0", port=port)