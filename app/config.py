import os

DATABASE_URL = os.getenv("DATABASE_URL", "mongodb://localhost:27017/planner")

APP_TITLE = "Planner API"
APP_DESCRIPTION = "Planner: events and users (MongoDB + Beanie). Iskander Zamanov, IVT-PO-401B."
APP_VERSION = "0.9.0"

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8080"))
