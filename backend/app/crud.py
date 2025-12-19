from uuid import uuid4

from sqlalchemy.orm import Session

from .models import Chain, Shipment
from .schemas import ShipmentCreate


# =============================================================================
# Chain CRUD
# =============================================================================
def create_chain(db: Session, status: str = "OPEN") -> Chain:
    new_chain = Chain(id=uuid4(), status=status)  # Generate new UUID
    db.add(new_chain)
    db.commit()
    db.refresh(new_chain)
    return new_chain


def get_chain(db: Session, chain_uuid) -> Chain:
    return db.query(Chain).filter(Chain.id == chain_uuid).first()


def list_chains(db: Session, status: str = None):
    query = db.query(Chain)
    if status:
        query = query.filter(Chain.status == status)
    return query.all()


# =============================================================================
# Shipment CRUD
# =============================================================================
def create_shipment(
    db: Session, shipment: ShipmentCreate, chain: Chain = None
):
    # If no chain is provided, create a new chain
    if not chain:
        chain = create_chain(db)

    new_shipment = Shipment(
        deal_number=shipment.deal_number,
        vessel_id=shipment.vessel_id,
        loadport_id=shipment.loadport_id,
        disport_id=shipment.disport_id,
        operator_id=shipment.operator_id,
        chain_id=chain.id,
    )
    db.add(new_shipment)
    db.commit()
    db.refresh(new_shipment)
    return new_shipment


def get_shipment(db: Session, shipment_uuid):
    return db.query(Shipment).filter(Shipment.uuid == shipment_uuid).first()


def list_shipments(db: Session, chain_uuid: str | None = None):
    query = db.query(Shipment)
    if chain_uuid:
        query = query.filter(Shipment.chain_id == chain_uuid)
    return query.all()
