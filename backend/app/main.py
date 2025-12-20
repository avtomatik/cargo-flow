from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from .database import init_db
from .dependencies import get_db
from .schemas import (ChainCreate, ChainResponse, ShipmentCreate,
                      ShipmentResponse)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


# =============================================================================
# App
# =============================================================================
app = FastAPI(
    title="Cargo Flow",
    description="Shipment, vessel, and insurance workflow engine",
    version="0.1.0",
    lifespan=lifespan,
)


# =============================================================================
# Shipments
# =============================================================================
@app.post("/shipments/", response_model=ShipmentResponse)
def create_shipment(
    shipment: ShipmentCreate,
    chain: ChainCreate | None = None,
    db: Session = Depends(get_db),
):
    # Existing chain?
    if shipment.chain_uuid:
        chain = get_chain(shipment.chain_uuid, db)
        if not chain:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Chain not found",
            )
    else:
        chain = None

    return create_shipment(shipment, chain, db)


@app.get("/shipments/{shipment_uuid}", response_model=ShipmentResponse)
def get_shipment(
    shipment_uuid: UUID,
    db: Session = Depends(get_db),
):
    shipment = get_shipment(shipment_uuid, db)
    if not shipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Shipment not found"
        )
    return shipment


@app.get("/shipments/", response_model=list[ShipmentResponse])
def list_shipments(
    chain_uuid: UUID | None = None,
    db: Session = Depends(get_db),
):
    return list_shipments(chain_uuid, db)


# =============================================================================
# Chains
# =============================================================================
@app.get("/chains/{chain_uuid}", response_model=ChainResponse)
def get_chain(
    chain_uuid: UUID,
    db: Session = Depends(get_db),
):
    chain = get_chain(chain_uuid, db)
    if not chain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Chain not found"
        )
    return chain


@app.get("/chains/", response_model=list[ChainResponse])
def list_chains(
    status: str | None = None,
    db: Session = Depends(get_db),
):
    return list_chains(status, db)
