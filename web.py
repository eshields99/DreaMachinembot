"""
Web deployment entry point
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

if __name__ == "__main__":
    from main import app
    import uvicorn
    port = int(os.getenv("PORT", 5000))
    uvicorn.run(app, host="0.0.0.0", port=port)