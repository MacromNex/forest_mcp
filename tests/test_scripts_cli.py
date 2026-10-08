#!/usr/bin/env python3
"""Regression tests for the FOREST CLI scripts (exit codes + non-empty artifacts).

Added while verifying README "Local Usage (Scripts)". BUG-B: save_fasta_results()
dropped every entry whose dot-bracket structure was empty, so the DNA-template and
microarray outputs were written as 0-byte files while the scripts printed success.
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts"
TEST_INPUT = ROOT / "examples" / "data" / "test.fa.txt"
BARCODES = ROOT / "examples" / "data" / "barcode25mer_100000.txt"


def run(script, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT / script), *args],
        cwd=ROOT, capture_output=True, text=True,
    )


def headers(path):
    return re.findall(r"^>", Path(path).read_text(), flags=re.M)


def test_dna_template_design_writes_nonempty_fasta(tmp_path):
    out = tmp_path / "templates.txt"
    r = run("dna_template_design.py",
            "--input", str(TEST_INPUT), "--barcodes", str(BARCODES),
            "--num_barcodes", "3", "--output", str(out))
    assert r.returncode == 0, r.stderr
    assert out.exists(), "no output file written"
    assert out.stat().st_size > 0, "BUG-B: DNA template output is empty"
    assert len(headers(out)) == 24, f"expected 24 templates, got {len(headers(out))}"


def test_microarray_design_writes_nonempty_fasta(tmp_path):
    out = tmp_path / "array.txt"
    r = run("microarray_design.py",
            "--input", str(TEST_INPUT), "--barcodes", str(BARCODES),
            "--num_barcodes", "2", "--output", str(out))
    assert r.returncode == 0, r.stderr
    assert out.exists(), "no output file written"
    assert out.stat().st_size > 0, "BUG-B: microarray output is empty"
    assert len(headers(out)) == 16, f"expected 16 capture sequences, got {len(headers(out))}"


def test_comprehensive_workflow_writes_four_nonempty_products(tmp_path):
    outdir = tmp_path / "wf"
    r = run("comprehensive_workflow.py",
            "--input", str(TEST_INPUT), "--barcodes", str(BARCODES),
            "--num_barcodes", "2", "--output_dir", str(outdir))
    assert r.returncode == 0, r.stderr
    for name in ("motifs.txt", "rna_library.txt", "dna_templates.txt", "microarray_barcodes.txt"):
        p = outdir / name
        assert p.exists() and p.stat().st_size > 0, f"BUG-B: {name} is empty/missing"


def test_bad_input_exits_nonzero(tmp_path):
    out = tmp_path / "nope.txt"
    r = run("motif_extraction.py",
            "--input", str(tmp_path / "missing.fa"), "--output", str(out))
    assert r.returncode != 0, "bad input must not exit 0"
    assert not (out.exists() and out.stat().st_size > 0)


def test_batch_motif_extraction_writes_per_file_products(tmp_path):
    second = tmp_path / "extra.fa.txt"
    second.write_text(TEST_INPUT.read_text())
    outdir = tmp_path / "batch"
    r = run("motif_extraction.py",
            "--inputs", f"{TEST_INPUT},{second}",
            "--output_dir", str(outdir), "--max_length", "134")
    assert r.returncode == 0, r.stderr
    for stem in ("test", "extra"):
        p = outdir / f"{stem}_motifs.txt"
        assert p.exists() and p.stat().st_size > 0, f"missing/empty {p}"


def test_batch_comprehensive_writes_per_file_subdirs(tmp_path):
    second = tmp_path / "extra2.fa.txt"
    second.write_text(TEST_INPUT.read_text())
    outdir = tmp_path / "wf_batch"
    r = run("comprehensive_workflow.py",
            "--inputs", f"{TEST_INPUT},{second}",
            "--barcodes", str(BARCODES), "--num_barcodes", "2",
            "--output_dir", str(outdir))
    assert r.returncode == 0, r.stderr
    for stem in ("test", "extra2"):
        for name in ("motifs.txt", "rna_library.txt", "dna_templates.txt", "microarray_barcodes.txt"):
            p = outdir / stem / name
            assert p.exists() and p.stat().st_size > 0, f"missing/empty {p}"


def test_batch_mode_without_output_dir_exits_nonzero(tmp_path):
    r = run("motif_extraction.py", "--inputs", str(TEST_INPUT))
    assert r.returncode != 0, "batch mode without --output_dir must not exit 0"


def test_comprehensive_zero_motifs_reports_failure(tmp_path):
    # Structure with no loop -> parser succeeds but nothing is extractable.
    fixture = tmp_path / "no_loop.fa.txt"
    fixture.write_text(">s1\nACGUACGUACGU\n............\n")
    outdir = tmp_path / "out"
    r = run("comprehensive_workflow.py",
            "--input", str(fixture), "--barcodes", str(BARCODES),
            "--num_barcodes", "2", "--output_dir", str(outdir))
    assert r.returncode != 0, "zero-motif workflow must not exit 0"
    assert "COMPREHENSIVE FOREST WORKFLOW COMPLETED" not in (r.stdout + r.stderr)


def _run_example(name, *args):
    return subprocess.run(
        [sys.executable, str(ROOT / "examples" / name), *args],
        cwd=ROOT, capture_output=True, text=True,
    )


def test_use_case_examples_are_self_contained(tmp_path):
    """The bundled examples must run without the absent repo/FOREST2020 upstream."""
    out = tmp_path
    cases = [
        ("use_case_1_motif_extraction.py", ["--max_length", "134"], out / "m1.txt"),
        ("use_case_2_library_design.py", ["--num_barcodes", "3"], out / "l2.txt"),
        ("use_case_3_dna_template_design.py", ["--num_barcodes", "3"], out / "t3.txt"),
        ("use_case_4_microarray_design.py", ["--num_barcodes", "2"], out / "a4.txt"),
    ]
    for name, extra, target in cases:
        r = _run_example(name, "--input", str(TEST_INPUT),
                         "--barcodes", str(BARCODES), "--output", str(target), *extra) \
            if "library" in name or "template" in name or "microarray" in name else \
            _run_example(name, "--input", str(TEST_INPUT), "--output", str(target), *extra)
        assert r.returncode == 0, f"{name} failed: {r.stderr}"
        assert target.stat().st_size > 0, f"{name} produced an empty file"

    wf = out / "wf"
    r = _run_example("use_case_5_comprehensive_workflow.py",
                     "--input", str(TEST_INPUT), "--barcodes", str(BARCODES),
                     "--num_barcodes", "2", "--output_dir", str(wf))
    assert r.returncode == 0, f"use_case_5 failed: {r.stderr}"
    for name in ("motifs.txt", "rna_library.txt", "dna_templates.txt", "microarray_barcodes.txt"):
        assert (wf / name).stat().st_size > 0, f"use_case_5: {name} empty"
