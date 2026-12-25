"""Offline tests with a fake model, so no API key is needed."""
import pytest
from langchain_core.language_models import FakeListChatModel

from agent import ask
from seed_db import seed

@pytest.fixture
def db(tmp_path):
    path = str(tmp_path / "t.db")
    seed(path)
    return path

def test_answers(db):
    llm = FakeListChatModel(responses=["```sql\nSELECT COUNT(*) FROM orders;\n```"])
    assert ask("how many orders?", llm, db)[2] == [(200,)]

def test_self_corrects(db):
    llm = FakeListChatModel(responses=["SELECT nope FROM orders", "SELECT COUNT(*) FROM customers"])
    assert ask("how many customers?", llm, db)[2] == [(8,)]

def test_blocks_writes(db):
    llm = FakeListChatModel(responses=["DROP TABLE orders"] * 3)
    with pytest.raises(RuntimeError):
        ask("delete everything", llm, db)
