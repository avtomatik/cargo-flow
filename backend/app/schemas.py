from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


# =============================================================================
# Shipment Schemas
# =============================================================================
class ShipmentBase(BaseModel):
    deal_number: int | None = Field(
        ..., description="Company's internal deal number"
    )
    vessel_id: int
    loadport_id: int
    disport_id: int
    operator_id: int
    status: str | None = Field("DRAFT", description="Shipment status")

    model_config = ConfigDict(from_attributes=True)


class ShipmentCreate(ShipmentBase):
    chain_uuid: UUID | None = None  # Optional: provide for existing chain
    created_at: date | None
    updated_at: date | None


class ShipmentResponse(ShipmentBase):
    uuid: UUID
    chain_uuid: UUID
    bill_of_ladings: list[str] = []
    coverages: list[str] = []


# =============================================================================
# Chain Schemas
# =============================================================================
class ChainBase(BaseModel):
    status: str | None = Field("OPEN", description="Chain status")

    model_config = ConfigDict(from_attributes=True)


class ChainCreate(ChainBase):
    id: UUID


class ChainResponse(ChainBase):
    id: UUID
    shipments: list[ShipmentResponse] = []


# =============================================================================
# Bill of Lading Schemas
# =============================================================================
class BillOfLadingBase(BaseModel):
    number: str
    date: date
    product: str
    quantity_mt: float
    quantity_bbl: float | None = None
    price_per_unit: float | None = None
    currency: str
    exchange_rate: float | None = None

    model_config = ConfigDict(from_attributes=True)


class BillOfLadingCreate(BillOfLadingBase):
    shipment_id: UUID


class BillOfLadingResponse(BillOfLadingBase):
    id: int


# =============================================================================
# Coverage Schemas
# =============================================================================
class CoverageBase(BaseModel):
    policy_id: int | None = None
    value_margin: float
    debit_note: str | None = "#"
    ordinary_risks_rate: float | None = 0.0
    war_risks_rate: float | None = 0.0
    date: date

    model_config = ConfigDict(from_attributes=True)


class CoverageCreate(CoverageBase):
    shipment_id: UUID


class CoverageResponse(CoverageBase):
    id: int
