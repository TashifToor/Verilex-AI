"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
from core.config import settings
from core.exceptions import VeriLexException
from db import db_manager

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    await db_manager.initialize()

    # Create database tables
    await db_manager.create_tables()

    yield
    try:
        from core.vectorstore import ingest_knowledge_base
        chunk_count = ingest_knowledge_base()
        if chunk_count:
            logger.info(f"Legal knowledge base ingested: {chunk_count} chunks")
    except Exception as e:
        # Non-fatal — the Legal Assistant will still work without RAG
        # context if this fails (e.g. missing dependency), it just won't
        # be grounded in the knowledge base.
        logger.warning(f"Knowledge base ingestion skipped: {e}")
    # Shutdown
    logger.info(f"Shutting down {settings.APP_NAME}")
    await db_manager.close()


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="VeriLex AI - Trust & Legal Intelligence Platform",
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_CREDENTIALS,
    allow_methods=settings.CORS_METHODS,
    allow_headers=settings.CORS_HEADERS,
)


# Exception handlers
@app.exception_handler(VeriLexException)
async def verilex_exception_handler(request: Request, exc: VeriLexException):
    """Handle VeriLex custom exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error_code": exc.error_code,
            "message": exc.message,
            "details": exc.details,
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred",
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "timestamp": datetime.utcnow().isoformat(),
        "database": "connected",
        "redis": "connected",
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
        "health": "/health",
    }

import models.user



# Import and include routers
from api.routes import (
    auth_router,
    users_router,
    contracts_router,
    documents_router,
    scams_router,
    business_router,
    reports_router,
    legal_router,
    settings_router,
    quick_checks_router,
)

app.include_router(auth_router, prefix="/api")
app.include_router(users_router, prefix="/api")
app.include_router(contracts_router, prefix="/api")
app.include_router(documents_router, prefix="/api")
app.include_router(scams_router, prefix="/api")
app.include_router(business_router, prefix="/api")
app.include_router(reports_router, prefix="/api")
app.include_router(legal_router, prefix="/api")
app.include_router(settings_router, prefix="/api")
app.include_router(quick_checks_router, prefix="/api")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD,
        workers=settings.WORKERS,
    )
