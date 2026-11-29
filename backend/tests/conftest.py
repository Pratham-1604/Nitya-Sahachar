"""Every test gets a fresh in-memory MongoDB with the seeded test data, and no AI keys."""

import mongomock
import pytest

from app import db, engine, llm, seed


@pytest.fixture(autouse=True)
def fresh_db(monkeypatch):
    monkeypatch.setattr(llm, "available", lambda: False)
    db.use(mongomock.MongoClient()["test"])
    seed.ensure_seeded()
    engine.STATE.clear()
    yield db.get()
    engine.STATE.clear()
    db.use(None)
