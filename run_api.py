
"""
SERYEN AI — API Launcher

Starts the SERYEN API server.
"""

import uvicorn

from config.settings import API_HOST, API_PORT


if __name__ == "__main__":
    print("Starting SERYEN API...")

    uvicorn.run(
        "api.server:app",
        host=API_HOST,
        port=API_PORT,
        reload=False,
    )
