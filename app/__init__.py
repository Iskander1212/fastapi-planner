"""Planner application package.

Components:
- config: application settings (DATABASE_URL etc.)
- database: MongoDB connection (Beanie/Motor) and generic Database class
- models: Beanie documents (Event, User) and Pydantic schemas
- routes: FastAPI APIRouters (events, users)
- main: FastAPI application factory (create_app) and lifespan
"""
