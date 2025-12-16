import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.main import app
from app.models import Operator, Port, Vessel

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"  # Use in-memory DB for testing
# =============================================================================
# Setup Test Database
# =============================================================================
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine
)


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)

    yield

    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session():
    db = TestingSessionLocal()

    yield db

    db.close()


# =============================================================================
# Fixtures
# =============================================================================
@pytest.fixture
def sample_operator(db_session):
    op = Operator(first_name="John", last_name="Doe", company_id=1)
    db_session.add(op)
    db_session.commit()
    db_session.refresh(op)
    return op


@pytest.fixture
def sample_ports(db_session):
    load_port = Port(name="Port A", country="Country X")
    dis_port = Port(name="Port B", country="Country Y")
    db_session.add_all([load_port, dis_port])
    db_session.commit()
    db_session.refresh(load_port)
    db_session.refresh(dis_port)
    return load_port, dis_port


@pytest.fixture
def sample_vessel(db_session):
    vessel = Vessel(imo="1234567", name="Vessel 1")
    db_session.add(vessel)
    db_session.commit()
    db_session.refresh(vessel)
    return vessel


@pytest.fixture(scope="module")
def client(setup_db):
    return TestClient(app)
