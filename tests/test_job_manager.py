#!/usr/bin/env python3
"""Unit tests for the job manager's output discovery."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from jobs.manager import JobManager  # noqa: E402


def test_find_output_files_includes_requested_output_dir(tmp_path):
    jm = JobManager(jobs_dir=tmp_path / "jobs")
    job_dir = tmp_path / "jobs" / "abc"
    job_dir.mkdir(parents=True)
    (job_dir / "job.log").write_text("log")

    outdir = tmp_path / "user_output"
    outdir.mkdir()
    (outdir / "a_motifs.txt").write_text(">a\nACGU\n")
    (outdir / "b_motifs.txt").write_text(">b\nACGU\n")

    files = jm._find_output_files(job_dir, {"output_dir": str(outdir)}, tmp_path)
    names = sorted(Path(f).name for f in files)
    assert names == ["a_motifs.txt", "b_motifs.txt"], names
    assert "job.log" not in names


def test_find_output_files_includes_single_output_file(tmp_path):
    jm = JobManager(jobs_dir=tmp_path / "jobs")
    job_dir = tmp_path / "jobs" / "abc"
    job_dir.mkdir(parents=True)
    out = tmp_path / "results.txt"
    out.write_text(">x\nACGU\n")

    files = jm._find_output_files(job_dir, {"output": str(out)}, tmp_path)
    assert str(out) in files, files


def test_save_metadata_is_atomic(tmp_path, monkeypatch):
    """A crash mid-write must leave the previous metadata intact (no truncated JSON)."""
    import json as json_mod
    import jobs.manager as jm_mod

    jm = JobManager(jobs_dir=tmp_path / "jobs")
    jm._save_metadata("j1", {"job_id": "j1", "status": "running"})

    def boom(*args, **kwargs):
        raise RuntimeError("simulated disk failure")

    monkeypatch.setattr(jm_mod.json, "dump", boom)
    jm._save_metadata("j1", {"job_id": "j1", "status": "completed"})
    monkeypatch.undo()

    loaded = jm._load_metadata("j1")
    assert loaded is not None, "metadata was lost / left unreadable"
    assert loaded["status"] == "running", loaded
