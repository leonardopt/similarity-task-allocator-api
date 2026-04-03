"""Entry point for the similarity task allocator API.

Re-exports the FastAPI app instance from apps/api/src/main so Vercel can
discover it at the repository root.
"""
from apps.api.src.main import app
