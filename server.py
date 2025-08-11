"""
Simplified server entry point for Replit deployment
"""
if __name__ == "__main__":
    import os
    # Direct import and execution
    import main
    import uvicorn
    
    port = int(os.getenv("PORT", 5000))
    uvicorn.run(main.app, host="0.0.0.0", port=port)