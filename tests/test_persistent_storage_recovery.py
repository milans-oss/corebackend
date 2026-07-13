import json
from pathlib import Path

import importlib.util

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("backend_main_storage_recovery", ROOT / "main.py")
main = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main)


def _historical_payload():
    data = main._default_workstream_payload()
    tasks = []
    responses = {}
    for i in range(40):
        tasks.append({"ngo_name": f"NGO {i}", "website": "", "background": "historical"})
        responses[str(i)] = {"submitted": True, "rank": 4, "reason": "real response"}
    data["pms"]["Milan"]["tasks"] = tasks
    data["pms"]["Milan"]["responses"] = responses
    return data


def test_recovers_real_workstream_over_demo_scaffold(tmp_path, monkeypatch):
    active = tmp_path / "active"
    legacy = tmp_path / "legacy"
    active.mkdir()
    legacy.mkdir()

    active_file = active / "workstream_data.json"
    legacy_file = legacy / "workstream_data.json"
    active_file.write_text(json.dumps(main._default_workstream_payload()), encoding="utf-8")
    legacy_file.write_text(json.dumps(_historical_payload()), encoding="utf-8")

    monkeypatch.setattr(main, "RUNS_DIR", active)
    monkeypatch.setattr(main, "WORKSTREAM_DATA_FILE", active_file)
    monkeypatch.setattr(main, "_candidate_runs_dirs", lambda: [active, legacy])

    result = main._recover_workstream_file_if_needed()
    assert result["recovered"] is True
    restored = json.loads(active_file.read_text(encoding="utf-8"))
    assert len(restored["pms"]["Milan"]["tasks"]) == 40
    assert len(restored["pms"]["Milan"]["responses"]) == 40


def test_does_not_replace_real_active_workstream(tmp_path, monkeypatch):
    active = tmp_path / "active"
    legacy = tmp_path / "legacy"
    active.mkdir()
    legacy.mkdir()

    active_file = active / "workstream_data.json"
    legacy_file = legacy / "workstream_data.json"
    active_file.write_text(json.dumps(_historical_payload()), encoding="utf-8")
    legacy_file.write_text(json.dumps(main._default_workstream_payload()), encoding="utf-8")

    monkeypatch.setattr(main, "RUNS_DIR", active)
    monkeypatch.setattr(main, "WORKSTREAM_DATA_FILE", active_file)
    monkeypatch.setattr(main, "_candidate_runs_dirs", lambda: [active, legacy])

    result = main._recover_workstream_file_if_needed()
    assert result["recovered"] is False
    restored = json.loads(active_file.read_text(encoding="utf-8"))
    assert len(restored["pms"]["Milan"]["tasks"]) == 40


def test_remote_recovery_replaces_demo_scaffold(tmp_path, monkeypatch):
    active = tmp_path / "active"
    active.mkdir()
    active_file = active / "workstream_data.json"
    active_file.write_text(json.dumps(main._default_workstream_payload()), encoding="utf-8")

    monkeypatch.setattr(main, "RUNS_DIR", active)
    monkeypatch.setattr(main, "WORKSTREAM_DATA_FILE", active_file)
    monkeypatch.setenv("ADMIN_PASSWORD", "secret")

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"ok": True, "data": _historical_payload()}

    monkeypatch.setattr(main.requests, "get", lambda *args, **kwargs: FakeResponse())
    monkeypatch.setattr(main, "_validate_public_http_url", lambda url: url)

    response = main.recover_workstream({
        "password": "secret",
        "source_base_url": "https://old-backend.example",
    })
    assert response.status_code == 200
    restored = json.loads(active_file.read_text(encoding="utf-8"))
    assert len(restored["pms"]["Milan"]["tasks"]) == 40
    assert len(restored["pms"]["Milan"]["responses"]) == 40


def test_remote_recovery_does_not_replace_stronger_active_without_force(tmp_path, monkeypatch):
    active = tmp_path / "active"
    active.mkdir()
    active_file = active / "workstream_data.json"
    active_file.write_text(json.dumps(_historical_payload()), encoding="utf-8")

    monkeypatch.setattr(main, "RUNS_DIR", active)
    monkeypatch.setattr(main, "WORKSTREAM_DATA_FILE", active_file)
    monkeypatch.setenv("ADMIN_PASSWORD", "secret")

    source = main._default_workstream_payload()
    result = main._write_recovered_workstream(source, "test", force=False)
    assert result["recovered"] is False
    assert result["reason"] == "source_not_stronger"
    restored = json.loads(active_file.read_text(encoding="utf-8"))
    assert len(restored["pms"]["Milan"]["tasks"]) == 40
