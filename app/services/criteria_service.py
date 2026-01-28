from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional
from uuid import UUID

from app.models import CriteriaTemplate, CriteriaItem
from app.schemas import (
    CriteriaTemplateCreate,
    CriteriaTemplateUpdate,
    CriteriaItemCreate,
    CriteriaItemUpdate,
)


# Criteria Templates
async def create_criteria_template(db: AsyncSession, template_data: CriteriaTemplateCreate) -> CriteriaTemplate:
    """Create a new criteria template with items."""
    template_dict = template_data.model_dump(exclude={"criteria_items"})
    template = CriteriaTemplate(**template_dict)
    db.add(template)
    await db.flush()

    # Add criteria items if provided
    for item_data in template_data.criteria_items:
        item = CriteriaItem(template_id=template.id, **item_data.model_dump())
        db.add(item)

    await db.commit()
    await db.refresh(template, ["criteria_items"])
    return template


async def get_criteria_template(db: AsyncSession, template_id: UUID) -> Optional[CriteriaTemplate]:
    """Get a criteria template by ID with items."""
    result = await db.execute(
        select(CriteriaTemplate)
        .options(selectinload(CriteriaTemplate.criteria_items))
        .where(CriteriaTemplate.id == template_id)
    )
    return result.scalar_one_or_none()


async def get_criteria_templates(
    db: AsyncSession, team_id: Optional[UUID] = None, skip: int = 0, limit: int = 100
) -> List[CriteriaTemplate]:
    """Get all criteria templates with optional team filter and pagination."""
    query = select(CriteriaTemplate).options(selectinload(CriteriaTemplate.criteria_items))
    if team_id:
        query = query.where(CriteriaTemplate.team_id == team_id)
    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    return list(result.scalars().all())


async def update_criteria_template(
    db: AsyncSession, template_id: UUID, template_data: CriteriaTemplateUpdate
) -> Optional[CriteriaTemplate]:
    """Update a criteria template."""
    template = await get_criteria_template(db, template_id)
    if not template:
        return None

    update_data = template_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(template, field, value)

    await db.commit()
    await db.refresh(template)
    return template


async def delete_criteria_template(db: AsyncSession, template_id: UUID) -> bool:
    """Delete a criteria template."""
    template = await get_criteria_template(db, template_id)
    if not template:
        return False

    await db.delete(template)
    await db.commit()
    return True


# Criteria Items
async def create_criteria_item(db: AsyncSession, template_id: UUID, item_data: CriteriaItemCreate) -> CriteriaItem:
    """Create a new criteria item."""
    item = CriteriaItem(template_id=template_id, **item_data.model_dump())
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


async def get_criteria_item(db: AsyncSession, item_id: UUID) -> Optional[CriteriaItem]:
    """Get a criteria item by ID."""
    result = await db.execute(select(CriteriaItem).where(CriteriaItem.id == item_id))
    return result.scalar_one_or_none()


async def get_criteria_items(db: AsyncSession, template_id: UUID) -> List[CriteriaItem]:
    """Get all criteria items for a template."""
    result = await db.execute(
        select(CriteriaItem)
        .where(CriteriaItem.template_id == template_id)
        .order_by(CriteriaItem.order)
    )
    return list(result.scalars().all())


async def update_criteria_item(
    db: AsyncSession, item_id: UUID, item_data: CriteriaItemUpdate
) -> Optional[CriteriaItem]:
    """Update a criteria item."""
    item = await get_criteria_item(db, item_id)
    if not item:
        return None

    update_data = item_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)

    await db.commit()
    await db.refresh(item)
    return item


async def delete_criteria_item(db: AsyncSession, item_id: UUID) -> bool:
    """Delete a criteria item."""
    item = await get_criteria_item(db, item_id)
    if not item:
        return False

    await db.delete(item)
    await db.commit()
    return True
