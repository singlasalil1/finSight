from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import upload_router, transactions_router, analytics_router, categories_router

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FinSight API",
    description="Personal Finance Analytics API",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload_router)
app.include_router(transactions_router)
app.include_router(analytics_router)
app.include_router(categories_router)


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "Welcome to FinSight API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
