"""FastAPI application entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config.settings import get_settings
from app.config.logging import setup_logging
from app.api.v1 import health_controller, campaign_controller, agent_controller
from app.services.rate_limit_service import get_rate_limit_service
from app.services.scheduler_service import get_scheduler_service

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting application...")
    
    # Initialize services
    await get_rate_limit_service()
    await get_scheduler_service()
    
    logger.info("Application started")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    
    # Cleanup
    rate_limit_service = await get_rate_limit_service()
    await rate_limit_service.close()
    
    scheduler_service = await get_scheduler_service()
    await scheduler_service.stop()
    
    logger.info("Application shut down")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Agentic LinkedIn AI - Automated connection request system",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_controller.router, prefix=settings.API_V1_PREFIX)
app.include_router(campaign_controller.router, prefix=settings.API_V1_PREFIX)
app.include_router(agent_controller.router, prefix=settings.API_V1_PREFIX)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
