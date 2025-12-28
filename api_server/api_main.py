from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

# Add parent directory to path for imports
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from api_server.endpoints.analysis_endpoints import router as analysis_router
import uvicorn
import os
from typing import List

try:
    import importlib
    _dotenv = importlib.import_module("dotenv")
    _load = getattr(_dotenv, "load_dotenv", None)
    if callable(_load):
        _env_path = os.path.join(os.path.dirname(__file__), ".env")
        _load(dotenv_path=_env_path)
except Exception:
    pass

app = FastAPI(title="KJ-QMT API", version="2.0")

_allow_origins_env = os.getenv("CORS_ALLOW_ORIGINS")
if _allow_origins_env:
    allowed_origins: List[str] = [o.strip() for o in _allow_origins_env.split(",") if o.strip()]
else:
    allowed_origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analysis_router, prefix="/api")


@app.get("/")
def root():
    return {"message": "Welcome to KJ-QMT API"}


if __name__ == "__main__":
    _host = os.getenv("HOST", "0.0.0.0")
    try:
        _port = int(os.getenv("PORT", "8000"))
    except ValueError:
        _port = 8000
    _reload = os.getenv("RELOAD", "true").lower() in ("1", "true", "yes")

    uvicorn.run("api_server.api_main:app", host=_host, port=_port, reload=_reload)

