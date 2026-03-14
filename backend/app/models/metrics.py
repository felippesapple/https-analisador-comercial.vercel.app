from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class Metric(BaseModel):
    """Metric model for tracking performance"""
    id: Optional[int] = None
    name: str = Field(..., description="Metric name")
    entity_id: int
    entity_type: str = Field(..., description="Type of entity (department, team, etc.)")
    value: float
    period_start: datetime
    period_end: datetime
    unit: str = Field(default="units")
    metadata: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Monthly Sales",
                "entity_id": 101,
                "entity_type": "department",
                "value": 85000,
                "period_start": "2024-01-01T00:00:00",
                "period_end": "2024-01-31T23:59:59",
                "unit": "BRL"
            }
        }


class MetricsSummary(BaseModel):
    """Summary of metrics for analysis"""
    total: float
    average: float
    min: float
    max: float
    count: int
    period_start: datetime
    period_end: datetime
    breakdown: Optional[Dict[str, Any]] = None
