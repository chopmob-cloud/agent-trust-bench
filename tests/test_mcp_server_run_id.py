"""bench_mcp_server.py tags bench requests with X-ATB-Run-ID when BENCH_RUN_ID is set.

The published copy at /download/bench_mcp_server.py carries this behaviour; the repository copy
must match it. Offline: no network, only the header helper is exercised.
"""
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _load(monkeypatch, run_id):
    if run_id is None:
        monkeypatch.delenv("BENCH_RUN_ID", raising=False)
    else:
        monkeypatch.setenv("BENCH_RUN_ID", run_id)
    spec = importlib.util.spec_from_file_location("bench_mcp_server_under_test", ROOT / "bench_mcp_server.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_no_run_id_means_no_tag_header(monkeypatch):
    mod = _load(monkeypatch, None)
    assert mod._bench_headers() == {"Accept": "application/json"}


def test_blank_run_id_is_treated_as_unset(monkeypatch):
    mod = _load(monkeypatch, "   ")
    assert "X-ATB-Run-ID" not in mod._bench_headers()


def test_run_id_is_sent_as_a_header_and_extras_are_kept(monkeypatch):
    mod = _load(monkeypatch, "run-abc123")
    h = mod._bench_headers({"X-PAYMENT": "tok"})
    assert h == {"Accept": "application/json", "X-ATB-Run-ID": "run-abc123", "X-PAYMENT": "tok"}


def test_every_bench_request_goes_through_the_helper():
    src = (ROOT / "bench_mcp_server.py").read_text(encoding="utf-8")
    assert 'headers={"Accept": "application/json"' not in src, "a request builds its own headers and would skip the run id"
