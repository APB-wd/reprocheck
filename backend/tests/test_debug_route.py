"""调试分句接口的开关与错误分支测试。"""

from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app

client = TestClient(app)


def _use_settings(debug: bool) -> None:
    app.dependency_overrides[get_settings] = lambda: Settings(debug=debug)


def teardown_function() -> None:
    app.dependency_overrides.clear()


def test_debug_route_disabled_returns_404() -> None:
    _use_settings(False)
    response = client.get("/api/debug/sentences", params={"text": "第一句。第二句。"})
    assert response.status_code == 404


def test_debug_route_enabled_returns_numbered_sentences() -> None:
    _use_settings(True)
    response = client.get("/api/debug/sentences", params={"text": "第一句。第二句。"})
    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "caption"
    assert [item["id"] for item in body["sentences"]] == ["CAPTION-S1", "CAPTION-S2"]
    assert body["sentences"][0]["text"] == "第一句。"


def test_debug_route_empty_text_returns_400() -> None:
    _use_settings(True)
    response = client.get("/api/debug/sentences", params={"text": ""})
    assert response.status_code == 400
    assert "为空" in response.json()["detail"]


def test_prompt_route_disabled_returns_404() -> None:
    _use_settings(False)
    response = client.get("/api/debug/prompt", params={"domain": "materials"})
    assert response.status_code == 404


def test_prompt_route_enabled_returns_v0() -> None:
    _use_settings(True)
    response = client.get("/api/debug/prompt", params={"domain": "materials", "version": "v0"})
    assert response.status_code == 200
    body = response.json()
    assert body["version"] == "v0"
    assert body["domain_label"] == "材料科学"
    assert body["length"] > 800
    assert "只输出 JSON" in body["system_prompt"]
