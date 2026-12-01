import os
import uvicorn

from app.config import HOST, PORT
from app.main import app

if __name__ == "__main__":
    use_reload = os.getenv("RELOAD", "false").lower() == "true"
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=use_reload)
