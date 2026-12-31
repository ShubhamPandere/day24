"""Day 24, Challenge 1: my own check. The API and the dashboard must be able to reach each other.

Reads files only (Docker is not needed). Paths are relative to the repo root.
"""
import re
from pathlib import Path
from urllib.parse import urlparse

import yaml


def compose():
    return yaml.safe_load(Path("docker-compose.yml").read_text(encoding="utf-8"))


def test_api_listens_on_all_interfaces():
    """127.0.0.1 inside a container is only that container: the healthcheck passes but no other service gets in."""
    text = Path("Dockerfile").read_text(encoding="utf-8")
    cmd = [line for line in text.splitlines() if line.startswith("CMD")]
    assert cmd, "Dockerfile has no CMD"
    assert "0.0.0.0" in cmd[-1] and "127.0.0.1" not in cmd[-1] and "localhost" not in cmd[-1]


def test_dashboard_reaches_api_by_service_name():
    services = compose()["services"]
    url = services["dashboard"]["environment"]["STORE_API_URL"]
    host = urlparse(url).hostname
    assert host in services and host != "dashboard", f"STORE_API_URL points at {host}, not the api service"
    assert host not in ("localhost", "127.0.0.1")


def test_dashboard_waits_for_a_healthy_api():
    depends = compose()["services"]["dashboard"]["depends_on"]
    assert depends["api"]["condition"] == "service_healthy"


def test_env_file_never_copied_into_image():
    lines = [l.strip() for l in Path(".dockerignore").read_text(encoding="utf-8").splitlines()]
    assert ".env" in lines


def test_build_job_needs_test():
    ci = yaml.safe_load(Path(".github/workflows/ci.yml").read_text(encoding="utf-8"))
    needs = ci["jobs"]["build"].get("needs")
    assert "test" in ([needs] if isinstance(needs, str) else needs or [])


def test_sql_guard_blocks_attach_and_detach():
    text = Path("t2s/guard.py").read_text(encoding="utf-8")
    forbidden = re.search(r"FORBIDDEN\s*=\s*\[(.*?)\]", text, re.S).group(1)
    assert '"ATTACH"' in forbidden and '"DETACH"' in forbidden
