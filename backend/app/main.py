from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from app.core.config import settings
from app.api.v1 import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    # Initialize database
    # Initialize vector DB
    # Initialize services
    yield
    # Shutdown
    # Cleanup resources


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="ReMind 回顾已有memoent",
    lifespan=lifespan,
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        f"http://{settings.frontend_host}:{settings.frontend_port}",  # Frontend URL (default 3000)
        "http://localhost:3001"  # Allow port 3001 for development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api/v1")

# Mount static files
app.mount("/", StaticFiles(directory=".", html=True), name="static")


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": settings.app_version}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )