"""
Allocations API endpoints
"""

from fastapi import APIRouter, HTTPException, status
from typing import List, Dict, Any

from ..models.goal import AllocationRequest, AllocationResponse, GoalAllocation
from ..services.goal_allocation import GoalAllocationService
from .goals import goals_db

router = APIRouter(prefix="/api/allocations", tags=["allocations"])

allocation_service = GoalAllocationService()

# In-memory storage for allocations
allocations_db: List[GoalAllocation] = []
allocation_id_counter = 1


@router.post("/", response_model=Dict[str, Any])
async def create_allocation(request: AllocationRequest):
    """
    Create goal allocation based on specified method
    """
    global allocation_id_counter

    # Find the goal
    goal = None
    for g in goals_db:
        if g.id == request.goal_id:
            goal = g
            break

    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")

    # Perform allocation
    try:
        result = allocation_service.allocate(request, goal)

        # Store allocations
        for allocation in result['allocations']:
            allocation.id = allocation_id_counter
            allocations_db.append(allocation)
            allocation_id_counter += 1

        return {
            "goal": goal.model_dump(),
            "allocations": [a.model_dump() for a in result['allocations']],
            "summary": result['summary']
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/goal/{goal_id}", response_model=List[GoalAllocation])
async def get_allocations_by_goal(goal_id: int):
    """Get all allocations for a specific goal"""
    allocations = [a for a in allocations_db if a.goal_id == goal_id]
    if not allocations:
        raise HTTPException(status_code=404, detail="No allocations found for this goal")
    return allocations


@router.get("/entity/{entity_id}", response_model=List[GoalAllocation])
async def get_allocations_by_entity(entity_id: int):
    """Get all allocations for a specific entity"""
    allocations = [a for a in allocations_db if a.entity_id == entity_id]
    if not allocations:
        raise HTTPException(status_code=404, detail="No allocations found for this entity")
    return allocations


@router.delete("/{allocation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_allocation(allocation_id: int):
    """Delete an allocation"""
    for idx, allocation in enumerate(allocations_db):
        if allocation.id == allocation_id:
            allocations_db.pop(idx)
            return
    raise HTTPException(status_code=404, detail="Allocation not found")
