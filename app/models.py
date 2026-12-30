"""The claims table, and the shapes of data the API accepts and returns."""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import DateTime, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

# The only status values the API will accept.
Status = Literal["Submitted", "In review", "Approved", "Rejected"]


class Claim(Base):
    """Database table: one row per claim."""

    __tablename__ = "claims"

    id: Mapped[int] = mapped_column(primary_key=True)
    policy_number: Mapped[str] = mapped_column(String(50))
    claimant_name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(1000))
    # Numeric stores exact decimals. Floats can introduce rounding errors.
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    status: Mapped[str] = mapped_column(String(20), default="Submitted")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


class ClaimCreate(BaseModel):
    """Data accepted by POST /api/claims."""

    policy_number: str = Field(min_length=1, max_length=50)
    claimant_name: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=1000)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    status: Status = "Submitted"


class ClaimUpdate(BaseModel):
    """Data accepted by PATCH /api/claims/{id}. Only status can change."""

    status: Status


class ClaimRead(BaseModel):
    """Data returned by the API."""

    # Allows Pydantic to read values from a Claim database object.
    model_config = ConfigDict(from_attributes=True)

    id: int
    policy_number: str
    claimant_name: str
    description: str
    amount: Decimal
    status: Status
    created_at: datetime
