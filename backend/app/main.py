"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .core.config import settings
from .api import ingest, mapping, join, model, pricing, backtest, export, quote

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.VERSION,
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


# Include routers
app.include_router(
    ingest.router,
    prefix=f"{settings.API_PREFIX}/ingest",
    tags=["Data Ingestion"],
)

app.include_router(
    mapping.router,
    prefix=f"{settings.API_PREFIX}/mapping",
    tags=["Data Mapping"],
)

app.include_router(
    join.router,
    prefix=f"{settings.API_PREFIX}/join",
    tags=["Data Joining"],
)

app.include_router(
    model.router,
    prefix=f"{settings.API_PREFIX}/model",
    tags=["GLM Modeling"],
)

app.include_router(
    pricing.router,
    prefix=f"{settings.API_PREFIX}/pricing",
    tags=["Pricing & Tariffs"],
)

app.include_router(
    backtest.router,
    prefix=f"{settings.API_PREFIX}/backtest",
    tags=["Backtesting"],
)

app.include_router(
    export.router,
    prefix=f"{settings.API_PREFIX}/export",
    tags=["Export"],
)

app.include_router(
    quote.router,
    prefix=f"{settings.API_PREFIX}/quote",
    tags=["Quotation"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
