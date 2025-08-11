#!/usr/bin/env python3
"""
Replit deployment wrapper - designed specifically for Replit's deployment system
This file is named specifically to be recognized by Replit's deployment auto-detection
"""
import os
import sys

# Ensure proper environment setup
os.environ['PORT'] = os.environ.get('PORT', '5000')
os.environ['PYTHONPATH'] = os.getcwd()

# Add current directory to Python path
sys.path.insert(0, os.getcwd())

def main():
    """Main deployment entry point"""
    try:
        # Import the FastAPI app
        from main import app
        import uvicorn
        
        # Get port from environment
        port = int(os.environ.get('PORT', 5000))
        host = os.environ.get('HOST', '0.0.0.0')
        
        print(f"Starting Dream Machine Bot on {host}:{port}")
        
        # Run the server
        uvicorn.run(
            app,
            host=host,
            port=port,
            log_level="info",
            access_log=True
        )
    except Exception as e:
        print(f"Deployment failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()