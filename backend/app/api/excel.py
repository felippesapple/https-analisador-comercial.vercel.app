"""
Excel API endpoints for import/export
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from typing import List, Dict, Any
from io import BytesIO

from ..services.excel_service import ExcelService
from .goals import goals_db
from .allocations import allocations_db

router = APIRouter(prefix="/api/excel", tags=["excel"])

excel_service = ExcelService()


@router.post("/import/entities")
async def import_entities(file: UploadFile = File(...)):
    """
    Import entities from Excel file
    """
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="File must be an Excel file (.xlsx or .xls)")

    try:
        content = await file.read()
        entities = excel_service.import_entities_from_excel(content)
        return {
            "message": "Entities imported successfully",
            "count": len(entities),
            "entities": entities
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@router.get("/export/allocations/{goal_id}")
async def export_allocations(goal_id: int):
    """
    Export allocations for a goal to Excel
    """
    # Find goal
    goal = None
    for g in goals_db:
        if g.id == goal_id:
            goal = g
            break

    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")

    # Get allocations
    allocations = [a for a in allocations_db if a.goal_id == goal_id]

    if not allocations:
        raise HTTPException(status_code=404, detail="No allocations found for this goal")

    # Convert to dictionaries
    allocations_data = [a.model_dump() for a in allocations]
    goal_data = goal.model_dump()

    # Calculate summary
    from ..services.goal_allocation import GoalAllocationService
    summary = GoalAllocationService.calculate_allocation_summary(allocations, goal)

    # Generate Excel
    excel_file = excel_service.export_allocations_to_excel(
        allocations_data,
        goal_data,
        summary
    )

    return StreamingResponse(
        excel_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename=allocations_goal_{goal_id}.xlsx"
        }
    )


@router.get("/template/{template_type}")
async def download_template(template_type: str):
    """
    Download Excel template for data import

    template_type: entities, metrics, or goals
    """
    valid_types = ['entities', 'metrics', 'goals']
    if template_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid template type. Must be one of: {', '.join(valid_types)}"
        )

    excel_file = excel_service.create_template_excel(template_type)

    return StreamingResponse(
        excel_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename=template_{template_type}.xlsx"
        }
    )
