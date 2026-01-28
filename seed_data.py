"""Seed data script for development and testing."""
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext

from app.database import AsyncSessionLocal
from app.models import (
    Team,
    Agent,
    CriteriaTemplate,
    CriteriaItem,
    Manager,
)
from app.models.criteria import ScoringType

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def create_seed_data():
    """Create seed data for development."""
    async with AsyncSessionLocal() as session:
        # Create teams
        sales_team = Team(
            name="Sales Team",
            description="Handles sales calls and customer acquisition"
        )
        support_team = Team(
            name="Support Team",
            description="Provides technical and customer support"
        )

        session.add_all([sales_team, support_team])
        await session.flush()

        # Create agents
        agents = [
            Agent(
                team_id=sales_team.id,
                name="John Doe",
                employee_id="EMP001",
                email="john.doe@example.com",
                is_active=True
            ),
            Agent(
                team_id=sales_team.id,
                name="Jane Smith",
                employee_id="EMP002",
                email="jane.smith@example.com",
                is_active=True
            ),
            Agent(
                team_id=support_team.id,
                name="Bob Johnson",
                employee_id="EMP003",
                email="bob.johnson@example.com",
                is_active=True
            ),
        ]
        session.add_all(agents)

        # Create criteria template for sales
        sales_template = CriteriaTemplate(
            team_id=sales_team.id,
            name="Sales Call Evaluation",
            description="Standard evaluation criteria for sales calls",
            is_default=True
        )
        session.add(sales_template)
        await session.flush()

        # Create criteria items for sales template
        sales_criteria = [
            CriteriaItem(
                template_id=sales_template.id,
                name="Greeting and Introduction",
                description="Did the agent greet the customer professionally and introduce themselves?",
                weight=0.15,
                scoring_type=ScoringType.SCALE_5,
                order=1
            ),
            CriteriaItem(
                template_id=sales_template.id,
                name="Needs Assessment",
                description="Did the agent effectively identify customer needs?",
                weight=0.25,
                scoring_type=ScoringType.SCALE_5,
                order=2
            ),
            CriteriaItem(
                template_id=sales_template.id,
                name="Product Knowledge",
                description="Did the agent demonstrate strong product knowledge?",
                weight=0.20,
                scoring_type=ScoringType.SCALE_5,
                order=3
            ),
            CriteriaItem(
                template_id=sales_template.id,
                name="Objection Handling",
                description="Did the agent handle objections effectively?",
                weight=0.20,
                scoring_type=ScoringType.SCALE_5,
                order=4
            ),
            CriteriaItem(
                template_id=sales_template.id,
                name="Closing",
                description="Did the agent attempt to close the sale or set next steps?",
                weight=0.20,
                scoring_type=ScoringType.SCALE_5,
                order=5
            ),
        ]
        session.add_all(sales_criteria)

        # Create criteria template for support
        support_template = CriteriaTemplate(
            team_id=support_team.id,
            name="Support Call Evaluation",
            description="Standard evaluation criteria for support calls",
            is_default=True
        )
        session.add(support_template)
        await session.flush()

        # Create criteria items for support template
        support_criteria = [
            CriteriaItem(
                template_id=support_template.id,
                name="Greeting and Empathy",
                description="Did the agent greet the customer warmly and show empathy?",
                weight=0.15,
                scoring_type=ScoringType.SCALE_5,
                order=1
            ),
            CriteriaItem(
                template_id=support_template.id,
                name="Problem Identification",
                description="Did the agent accurately identify the customer's problem?",
                weight=0.25,
                scoring_type=ScoringType.SCALE_5,
                order=2
            ),
            CriteriaItem(
                template_id=support_template.id,
                name="Technical Knowledge",
                description="Did the agent demonstrate technical expertise?",
                weight=0.25,
                scoring_type=ScoringType.SCALE_5,
                order=3
            ),
            CriteriaItem(
                template_id=support_template.id,
                name="Resolution",
                description="Did the agent resolve the issue or provide a clear path forward?",
                weight=0.25,
                scoring_type=ScoringType.SCALE_5,
                order=4
            ),
            CriteriaItem(
                template_id=support_template.id,
                name="Follow-up",
                description="Did the agent confirm resolution and offer additional help?",
                weight=0.10,
                scoring_type=ScoringType.SCALE_5,
                order=5
            ),
        ]
        session.add_all(support_criteria)

        # Create a manager account
        manager = Manager(
            email="manager@example.com",
            password_hash=pwd_context.hash("password123"),
            name="Admin Manager",
            is_active=True
        )
        session.add(manager)

        await session.commit()
        print("✓ Seed data created successfully")
        print("\nCreated:")
        print("  - 2 teams (Sales, Support)")
        print("  - 3 agents")
        print("  - 2 criteria templates with items")
        print("  - 1 manager (manager@example.com / password123)")


if __name__ == "__main__":
    asyncio.run(create_seed_data())
