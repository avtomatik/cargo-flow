import uuid
from enum import Enum as PyEnum

from sqlalchemy import (Column, Date, DateTime, Enum, Float, ForeignKey,
                        Integer, Numeric, String, UniqueConstraint, func)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .database import Base


class DocumentCategory(PyEnum):
    """
    Enum for Document Categories
    """

    CLASS_CERTIFICATE = "Class Certificate"
    CLASS_REPORT = "Class Report"
    HM_POLICY = "H M Policy"
    PI_POLICY = "P I Policy"
    Q88 = "Q88"


class BillOfLading(Base):
    """
    **BillOfLading Model** - Represents bills of lading associated with the
    shipment.
    """

    __tablename__ = "bill_of_ladings"

    id = Column(Integer, primary_key=True, index=True)
    shipment_id = Column(
        UUID(as_uuid=True),
        ForeignKey("shipments.uuid", ondelete="CASCADE"),
        nullable=False,
    )
    number = Column(String(255), nullable=False)
    date = Column(Date, nullable=False)
    product = Column(String(255), nullable=False)
    quantity_mt = Column(Numeric(10, 2), nullable=False)
    quantity_bbl = Column(Numeric(10, 2), nullable=True)
    price_per_unit = Column(Numeric(10, 2), nullable=True)
    currency = Column(String(3), nullable=False)
    exchange_rate = Column(Numeric(10, 4), nullable=True)

    shipment = relationship(
        "Shipment", back_populates="bill_of_ladings", passive_deletes=True
    )

    def __repr__(self):
        return (
            f"<BillOfLading(number='{self.number}', "
            f"shipment_id='{self.shipment_id}', product='{self.product}', "
            f"quantity_mt={self.quantity_mt}, currency='{self.currency}')>"
        )


class Chain(Base):
    """
    **Chain Model** - Represents a series of shipments.
    """

    __tablename__ = "chains"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        nullable=False,
    )
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    status = Column(String(20), default="OPEN")  # OPEN, COMPLETED, CANCELLED

    # One-to-many relationship with shipments (a chain can have multiple shipments)  # noqa: E501
    shipments = relationship("Shipment", back_populates="chain")

    def __repr__(self):
        return f"<Chain(id='{self.id}', status='{self.status}')>"


class Company(Base):
    """
    **Company Model** - Represents a company (could be the provider or insured).  # noqa: E501
    """

    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True)
    address = Column(String(255), nullable=True)
    country = Column(String(64), nullable=False)

    policies_provided = relationship(
        "Policy", foreign_keys="Policy.provider_id", back_populates="provider"
    )
    policies_insured = relationship(
        "Policy", foreign_keys="Policy.insured_id", back_populates="insured"
    )

    documents = relationship("Document", back_populates="provider")

    def __repr__(self):
        return f"<Company(name='{self.name}', country='{self.country}')>"


class Coverage(Base):
    """
    **Coverage Model** - Represents marine cargo insurance associated with the
    shipment.
    """

    __tablename__ = "coverages"

    id = Column(Integer, primary_key=True, index=True)
    shipment_id = Column(
        UUID(as_uuid=True),
        ForeignKey("shipments.uuid", ondelete="CASCADE"),
        nullable=False,
    )
    policy_id = Column(
        Integer, ForeignKey("policies.id", ondelete="SET NULL"), nullable=True
    )
    value_margin = Column(Float, nullable=False)

    debit_note = Column(String(255), default="#")
    ordinary_risks_rate = Column(Numeric(5, 4), default=0.0)
    war_risks_rate = Column(Numeric(5, 4), default=0.0)
    date = Column(Date, nullable=False)

    shipment = relationship("Shipment", back_populates="coverages")
    policy = relationship("Policy", back_populates="coverages")

    __table_args__ = (UniqueConstraint("shipment_id", name="uq_shipment_id"),)

    def __repr__(self):
        return (
            f"<Coverage(shipment_id='{self.shipment_id}', "
            f"policy_id='{self.policy_id}', value_margin={self.value_margin}, "
            f"ordinary_risks_rate={self.ordinary_risks_rate})>"
        )


class Document(Base):
    """
    **Document Model** - Represents documents related to vessels and shipments.
    """

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=True)
    category = Column(Enum(DocumentCategory), nullable=False)
    vessel_id = Column(
        Integer, ForeignKey("vessels.id", ondelete="CASCADE"), nullable=False
    )
    provider_id = Column(
        Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True
    )
    number = Column(String(64), nullable=True)
    date = Column(DateTime, nullable=False)

    vessel = relationship("Vessel", back_populates="documents")
    provider = relationship("Company", back_populates="documents")

    def __repr__(self):
        return (
            f"<Document(filename='{self.filename}', "
            f"category='{self.category.name}', vessel_id={self.vessel_id}, "
            f"provider_id={self.provider_id}, number='{self.number}', "
            f"date={self.date})>"
        )


class Operator(Base):
    """
    **Operator Model** - Represents an individual or entity responsible for
    the shipment.
    """

    __tablename__ = "operators"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(64), nullable=False)
    last_name = Column(String(64), nullable=False)

    shipments = relationship("Shipment", back_populates="operator")

    def __repr__(self):
        return (
            f"<Operator(first_name='{self.first_name}', "
            f"last_name='{self.last_name}')>"
        )


class Policy(Base):
    """
    **Policy Model** - Represents a marine cargo insurance policy.
    """

    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(
        Integer, ForeignKey("companies.id", ondelete="RESTRICT")
    )
    insured_id = Column(
        Integer, ForeignKey("companies.id", ondelete="RESTRICT")
    )
    number = Column(String(255), nullable=False)
    inception = Column(DateTime, nullable=False)
    expiry = Column(DateTime, nullable=True)

    provider = relationship("Company", foreign_keys=[provider_id])
    insured = relationship("Company", foreign_keys=[insured_id])

    coverages = relationship("Coverage", back_populates="policy")

    def __repr__(self):
        return (
            f"<Policy(number='{self.number}', "
            f"provider_id='{self.provider_id}', "
            f"insured_id='{self.insured_id}')>"
        )


class Port(Base):
    """
    **Port Model** - Represents a port with its location and regions.
    """

    __tablename__ = "ports"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(64), nullable=False)
    country = Column(String(64), nullable=False)
    region = Column(String(64), nullable=True)

    # Relationships to shipments
    loadport_shipments = relationship(
        "Shipment",
        foreign_keys="Shipment.loadport_id",
        back_populates="loadport",
    )
    disport_shipments = relationship(
        "Shipment",
        foreign_keys="Shipment.disport_id",
        back_populates="disport",
    )

    @property
    def location(self):
        return f"{self.name}, {self.country}"

    def __repr__(self):
        return f"<Port(name='{self.name}', country='{self.country}')>"


class Shipment(Base):
    """
    **Shipment Model** - Represents the shipment (including company reference, ports, and chain).  # noqa: E501
    """

    __tablename__ = "shipments"

    # Local company ID (deal_number) - not unique but indexed
    deal_number = Column(Integer, index=True)  # Indexed for fast lookups

    # UUID for durable, global tracking
    uuid = Column(
        UUID(as_uuid=True),
        default=uuid.uuid4,
        unique=True,
        nullable=False,
        primary_key=True,
    )

    # Foreign Keys
    vessel_id = Column(
        Integer, ForeignKey("vessels.id", ondelete="RESTRICT"), nullable=False
    )
    loadport_id = Column(
        Integer, ForeignKey("ports.id", ondelete="RESTRICT"), nullable=False
    )
    disport_id = Column(
        Integer, ForeignKey("ports.id", ondelete="RESTRICT"), nullable=False
    )
    operator_id = Column(
        Integer,
        ForeignKey("operators.id", ondelete="RESTRICT"),
        nullable=False,
    )
    chain_id = Column(
        UUID(as_uuid=True),
        ForeignKey("chains.id", ondelete="RESTRICT"),
        nullable=False,
    )

    # Relationships
    vessel = relationship("Vessel", back_populates="shipments")
    loadport = relationship(
        "Port", foreign_keys=[loadport_id], back_populates="loadport_shipments"
    )
    disport = relationship(
        "Port", foreign_keys=[disport_id], back_populates="disport_shipments"
    )
    operator = relationship("Operator", back_populates="shipments")
    chain = relationship("Chain", back_populates="shipments")

    # Related Models
    bill_of_ladings = relationship(
        "BillOfLading",
        back_populates="shipment",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    coverages = relationship(
        "Coverage",
        back_populates="shipment",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # Shipment state and timestamps
    status = Column(
        String(20), default="DRAFT"
    )  # Could be DRAFT, VALIDATED, etc.
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    def __repr__(self):
        return (
            f"<Shipment(uuid='{self.uuid}', deal_number='{self.deal_number}', "
            f"loadport='{self.loadport.name}', disport='{self.disport.name}')>"
        )


class Vessel(Base):
    """
    **Vessel Model** - Represents a vessel with IMO number, and vessel-specific
    documents.
    """

    __tablename__ = "vessels"

    id = Column(Integer, primary_key=True, index=True)
    imo = Column(String(7), unique=True, nullable=False)  # 7-digit IMO number
    name = Column(String(64), nullable=False)
    date_built = Column(Date)
    vessel_type = Column(String(64))
    gross_tonnage = Column(Numeric(10, 2))
    deadweight = Column(Numeric(10, 2))

    documents = relationship("Document", back_populates="vessel")
    shipments = relationship("Shipment", back_populates="vessel")

    def __repr__(self):
        return f"<Vessel(imo='{self.imo}', name='{self.name}')>"
