import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import TaskIn, app


def test_title_is_trimmed():
    assert TaskIn(title="  Docker  ").title == "Docker"


@pytest.mark.parametrize("title", ["", "   ", "x" * 201])
def test_invalid_title_is_rejected(title):
    with pytest.raises(ValidationError):
        TaskIn(title=title)


def test_health():
    assert TestClient(app).get("/health").json() == {"status": "ok"}
