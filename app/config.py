import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = str(BASE_DIR / "templates")

DATABASE_URL = os.getenv("DATABASE_URL", "mongodb://localhost:27017/planner")

APP_TITLE = "Planner API & UI"
APP_DESCRIPTION = "Planner: events and users with Jinja2 UI (MongoDB + Beanie). Iskander Zamanov, IVT-PO-401B."
APP_VERSION = "1.0.0"

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8080"))
