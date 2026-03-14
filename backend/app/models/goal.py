from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class AllocationMethod(str, Enum):
    """Methods for goal allocation"""
    EQUAL = "equal"
    PROPORTIONAL = "proportional"
    WEIGHTED = "weighted"
    CUSTOM = "custom"


class Goal(BaseModel):
    """Goal model for managing organizational goals"""
    id: Optional[int] = None
    name: str = Field(..., description="Goal name")
    description: Optional[str] = None
    target_value: float = Field(..., description="Target value to achieve")
    unit: str = Field(default="units", description="Measurement unit")
    start_date: datetime
    end_date: datetime
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Annual Sales Goal",
                "description": "Total sales target for the year",
                "target_value": 1000000,
                "unit": "BRL",
                "start_date": "2024-01-01T00:00:00",
                "end_date": "2024-12-31T23:59:59"
            }
        }


class GoalAllocation(BaseModel):
    """Goal allocation to departments or entities"""
    id: Optional[int] = None
    goal_id: int
    entity_id: int
    entity_name: str
    allocated_value: float
    weight: Optional[float] = None
    allocation_method: AllocationMethod
    metadata: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "goal_id": 1,
                "entity_id": 101,
                "entity_name": "Sales Department",
                "allocated_value": 250000,
                "weight": 0.25,
                "allocation_method": "weighted"
            }
        }


class AllocationRequest(BaseModel):
    """Request model for goal allocation"""
    goal_id: int
    entities: List[Dict[str, Any]] = Field(
        ...,
        description="List of entities with their weights or capacities"
    )
    method: AllocationMethod = AllocationMethod.PROPORTIONAL

    class Config:
        json_schema_extra = {
            "example": {
                "goal_id": 1,
                "entities": [
                    {"id": 101, "name": "Sales North", "weight": 0.3},
                    {"id": 102, "name": "Sales South", "weight": 0.25},
                    {"id": 103, "name": "Sales East", "weight": 0.25},
                    {"id": 104, "name": "Sales West", "weight": 0.2}
                ],
                "method": "weighted"
            }
        }


class AllocationResponse(BaseModel):
    """Response model for goal allocation"""
    goal: Goal
    allocations: List[GoalAllocation]
    total_allocated: float
    allocation_percentage: float
    summary: Dict[str, Any]
