from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from uuid import UUID

from app.database import get_db
from app.schemas import (
    CriteriaTemplateCreate,
    CriteriaTemplateUpdate,
    CriteriaTemplateResponse,
    CriteriaItemCreate,
    CriteriaItemUpdate,
    CriteriaItemResponse,
)
from app.services import criteria_service

router = APIRouter()


# Criteria Templates
@router.post("/templates", response_model=CriteriaTemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_template(template_data: CriteriaTemplateCreate, db: AsyncSession = Depends(get_db)):
    """Create a new criteria template with items."""
    return await criteria_service.create_criteria_template(db, template_data)


@router.get("/templates", response_model=List[CriteriaTemplateResponse])
async def list_templates(
    team_id: Optional[UUID] = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    """List all criteria templates, optionally filtered by team."""
    return await criteria_service.get_criteria_templates(db, team_id, skip, limit)


@router.get("/templates/{template_id}", response_model=CriteriaTemplateResponse)
async def get_template(template_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get a criteria template by ID."""
    template = await criteria_service.get_criteria_template(db, template_id)
    if not template:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template not found")
    return template


@router.put("/templates/{template_id}", response_model=CriteriaTemplateResponse)
async def update_template(
    template_id: UUID, template_data: CriteriaTemplateUpdate, db: AsyncSession = Depends(get_db)
):
    """Update a criteria template."""
    template = await criteria_service.update_criteria_template(db, template_id, template_data)
    if not template:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template not found")
    return template


@router.delete("/templates/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_template(template_id: UUID, db: AsyncSession = Depends(get_db)):
    """Delete a criteria template."""
    success = await criteria_service.delete_criteria_template(db, template_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template not found")


# Criteria Items
@router.post("/templates/{template_id}/items", response_model=CriteriaItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(template_id: UUID, item_data: CriteriaItemCreate, db: AsyncSession = Depends(get_db)):
    """Create a new criteria item for a template."""
    return await criteria_service.create_criteria_item(db, template_id, item_data)


@router.get("/templates/{template_id}/items", response_model=List[CriteriaItemResponse])
async def list_items(template_id: UUID, db: AsyncSession = Depends(get_db)):
    """List all criteria items for a template."""
    return await criteria_service.get_criteria_items(db, template_id)


@router.get("/items/{item_id}", response_model=CriteriaItemResponse)
async def get_item(item_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get a criteria item by ID."""
    item = await criteria_service.get_criteria_item(db, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Criteria item not found")
    return item


@router.put("/items/{item_id}", response_model=CriteriaItemResponse)
async def update_item(item_id: UUID, item_data: CriteriaItemUpdate, db: AsyncSession = Depends(get_db)):
    """Update a criteria item."""
    item = await criteria_service.update_criteria_item(db, item_id, item_data)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Criteria item not found")
    return item


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: UUID, db: AsyncSession = Depends(get_db)):
    """Delete a criteria item."""
    success = await criteria_service.delete_criteria_item(db, item_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Criteria item not found")
