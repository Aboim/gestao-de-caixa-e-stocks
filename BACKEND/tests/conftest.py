import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import BACKEND.models as models
import BACKEND.database as database


@pytest.fixture(scope="function")
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    models.Base.metadata.create_all(bind=engine)

    test_sessionmaker = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    orig_engine = database.engine
    orig_SessionLocal = database.SessionLocal

    database.engine = engine
    database.SessionLocal = test_sessionmaker

    import BACKEND.main as main_module
    main_SessionLocal = main_module.SessionLocal
    main_engine = main_module.engine
    main_module.SessionLocal = test_sessionmaker
    main_module.engine = engine

    from fastapi.testclient import TestClient

    with TestClient(main_module.app) as tc:
        yield tc

    database.engine = orig_engine
    database.SessionLocal = orig_SessionLocal
    main_module.SessionLocal = main_SessionLocal
    main_module.engine = main_engine


@pytest.fixture(scope="function")
def auth_headers(client):
    resp = client.post("/auth/login", json={"username": "admin", "password": "admin"})
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
