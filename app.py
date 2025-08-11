#!/usr/bin/env python3
"""
Alternative entry point for deployment systems that expect app.py
"""
from main import app

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.getenv("PORT", 5000))
    uvicorn.run(app, host="0.0.0.0", port=port)