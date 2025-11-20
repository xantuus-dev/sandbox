"""Main FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config import settings
from src.api.routes import agents, workflows, tools, health
from src.observability.logger import configure_logging

# Configure logging
configure_logging()

# Create FastAPI app
app = FastAPI(
    title="Xantuus AI - Agentic Process Automation Platform",
    description="Enterprise-grade platform for autonomous AI agents",
    version="0.1.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(agents.router, prefix="/api/v1", tags=["agents"])
app.include_router(workflows.router, prefix="/api/v1", tags=["workflows"])
app.include_router(tools.router, prefix="/api/v1", tags=["tools"])


@app.on_event("startup")
async def startup_event():
    """Startup event handler."""
    print("🚀 Xantuus AI Platform starting up...")
    print(f"📍 Environment: {settings.environment}")
    print(f"🔑 Auth enabled: {settings.enable_auth}")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler."""
    print("👋 Xantuus AI Platform shutting down...")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
    )
