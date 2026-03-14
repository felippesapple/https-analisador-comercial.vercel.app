"""
Goals API endpoints
"""

from fastapi import APIRouter, HTTPException, status
from typing import List
from datetime import datetime

from ..models.goal import Goal

router = APIRouter(prefix="/api/goals", tags=["goals"])

# In-memory storage (replace with database in production)
goals_db: List[Goal] = []
goal_id_counter = 1


@router.post("/", response_model=Goal, status_code=status.HTTP_201_CREATED)
async def create_goal(goal: Goal):
    """Create a new goal"""
    global goal_id_counter
    goal.id = goal_id_counter
    goal.created_at = datetime.now()
    goal.updated_at = datetime.now()
    goals_db.append(goal)
    goal_id_counter += 1
    return goal


@router.get("/", response_model=List[Goal])
async def list_goals():
    """List all goals"""
    return goals_db


@router.get("/{goal_id}", response_model=Goal)
async def get_goal(goal_id: int):
    """Get a specific goal by ID"""
    for goal in goals_db:
        if goal.id == goal_id:
            return goal
    raise HTTPException(status_code=404, detail="Goal not found")


@router.put("/{goal_id}", response_model=Goal)
async def update_goal(goal_id: int, updated_goal: Goal):
    """Update a goal"""
    for idx, goal in enumerate(goals_db):
        if goal.id == goal_id:
            updated_goal.id = goal_id
            updated_goal.created_at = goal.created_at
            updated_goal.updated_at = datetime.now()
            goals_db[idx] = updated_goal
            return updated_goal
    raise HTTPException(status_code=404, detail="Goal not found")


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_goal(goal_id: int):
    """Delete a goal"""
    for idx, goal in enumerate(goals_db):
        if goal.id == goal_id:
            goals_db.pop(idx)
            return
    raise HTTPException(status_code=404, detail="Goal not found")
