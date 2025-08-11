#!/usr/bin/env python3
"""Simple test server to debug FastAPI issues"""

import os
from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Test server working", "port": os.getenv("PORT", "unknown")}

@app.post("/webhook")
async def webhook():
    return {"status": "webhook working"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"Starting test server on port {port}")
    uvicorn.run(app, host="0.0.0.0", port=port)