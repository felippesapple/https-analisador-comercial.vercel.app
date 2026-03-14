from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class Department(BaseModel):
    """Department model"""
    id: Optional[int] = None
    name: str = Field(..., description="Department name")
    code: str = Field(..., description="Department code")
    description: Optional[str] = None
    capacity: Optional[float] = Field(None, description="Department capacity/weight")
    metadata: Optional[Dict[str, Any]] = None
    active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Sales Department",
                "code": "SALES",
                "description": "Responsible for all sales activities",
                "capacity": 1.0,
                "active": True
            }
        }
