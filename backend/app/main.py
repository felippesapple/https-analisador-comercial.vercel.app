"""
Main FastAPI application
Goal Allocation and Data Analysis System
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .api import goals_router, allocations_router, excel_router, analytics_router

app = FastAPI(
    title="Goal Allocation & Analytics API",
    description="API for goal allocation, data analysis, and Excel integration",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(goals_router)
app.include_router(allocations_router)
app.include_router(excel_router)
app.include_router(analytics_router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Goal Allocation & Analytics API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "goals": "/api/goals",
            "allocations": "/api/allocations",
            "excel": "/api/excel",
            "analytics": "/api/analytics"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "goal-allocation-api"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
