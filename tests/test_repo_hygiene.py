#!/usr/bin/env python3
"""Guard tests: running the test suite must not modify tracked files."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = "reports/step7_integration.json"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


pytestmark = pytest.mark.skipif(not (ROOT / ".git").exists(), reason="not a git checkout")


def test_results_path_is_ignored():
    r = git("check-ignore", "-q", "test_results/step7_integration.json")
    assert r.returncode == 0, "test_results/ must be git-ignored"


def test_integration_runner_does_not_modify_tracked_snapshot():
    subprocess.run([sys.executable, "tests/run_integration_tests.py"],
                   cwd=ROOT, capture_output=True, text=True, timeout=300)
    diff = git("status", "--porcelain", "--", SNAPSHOT).stdout.strip()
    assert diff == "", f"{SNAPSHOT} was modified by a test run:\n{diff}"


def test_mcp_tools_runner_reports_real_tool_count():
    r = subprocess.run([sys.executable, "tests/test_mcp_tools.py"],
                       cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Found 19 tools" in r.stdout, r.stdout
