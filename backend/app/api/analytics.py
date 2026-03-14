"""
Analytics API endpoints
"""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from pydantic import BaseModel

from ..services.analytics import AnalyticsService

router = APIRouter(prefix="/api/analytics", tags=["analytics"])

analytics_service = AnalyticsService()


class PerformanceRequest(BaseModel):
    actual_values: List[float]
    target_values: List[float]


class TimeSeriesRequest(BaseModel):
    metrics: List[Dict[str, Any]]
    value_column: str = 'value'


class DistributionRequest(BaseModel):
    values: List[float]


class OutlierRequest(BaseModel):
    values: List[float]
    method: str = 'iqr'


class CorrelationRequest(BaseModel):
    data: Dict[str, List[float]]


class ForecastRequest(BaseModel):
    historical_values: List[float]
    periods: int = 3


@router.post("/performance")
async def analyze_performance(request: PerformanceRequest):
    """
    Analyze performance comparing actual vs target values
    """
    try:
        metrics = analytics_service.calculate_performance_metrics(
            request.actual_values,
            request.target_values
        )
        return metrics
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/timeseries")
async def analyze_timeseries(request: TimeSeriesRequest):
    """
    Analyze time series data for trends
    """
    try:
        analysis = analytics_service.analyze_time_series(
            request.metrics,
            request.value_column
        )
        return analysis
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/distribution")
async def analyze_distribution(request: DistributionRequest):
    """
    Calculate distribution metrics
    """
    if not request.values:
        raise HTTPException(status_code=400, detail="Values list cannot be empty")

    try:
        distribution = analytics_service.calculate_distribution_metrics(request.values)
        return distribution
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/outliers")
async def identify_outliers(request: OutlierRequest):
    """
    Identify outliers in dataset
    """
    if request.method not in ['iqr', 'zscore']:
        raise HTTPException(status_code=400, detail="Method must be 'iqr' or 'zscore'")

    try:
        outliers = analytics_service.identify_outliers(request.values, request.method)
        return outliers
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/correlation")
async def analyze_correlation(request: CorrelationRequest):
    """
    Perform correlation analysis
    """
    if len(request.data) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 variables for correlation")

    try:
        correlation = analytics_service.correlation_analysis(request.data)
        return correlation
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/forecast")
async def forecast_values(request: ForecastRequest):
    """
    Generate simple forecast using linear regression
    """
    try:
        forecast = analytics_service.forecast_simple(
            request.historical_values,
            request.periods
        )
        return forecast
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
