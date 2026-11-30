# FOREST MCP

**RNA terminal-motif extraction and structure-library probe design via Docker**

An MCP (Model Context Protocol) server for FOREST (Folded RNA Element Profiling with Structure library). It extracts terminal motifs from RNA secondary structures and designs probe libraries for multiplexed affinity assays:
- Extract terminal RNA motifs from dot-bracket secondary structures
- Design RNA probe libraries by combining motifs with DNA barcodes
- Generate DNA templates with a T7 promoter for oligonucleotide pool synthesis
- Design microarray capture sequences for RNA probes
- Run the complete workflow, as single jobs or in batch, with background job tracking

## Quick Start with Docker

### Approach 1: Pull Pre-built Image from GitHub
```bash
docker pull ghcr.io/macromnex/forest_mcp:latest
claude mcp add forest -- docker run -i --rm --user `id -u`:`id -g` -v `pwd`:`pwd` ghcr.io/macromnex/forest_mcp:latest
```

### Approach 2: Build Docker Image Locally
```bash
git clone https://github.com/MacromNex/forest_mcp.git
cd forest_mcp
docker build -t forest_mcp:latest .
claude mcp add forest -- docker run -i --rm --user `id -u`:`id -g` -v `pwd`:`pwd` forest_mcp:latest
```

**Note:** Run from your project directory; `` `pwd` `` is mounted so the server can read your inputs and write outputs.
Use absolute paths under that directory for input and output files.

**Requirements:**
- Docker
- Claude Code installed
- Git (to clone the repository, Approach 2 only)

**About the Docker Flags:**
- `-i` — Interactive mode for Claude Code
- `--rm` — Automatically remove container after exit
- `` --user `id -u`:`id -g` `` — Runs the container as your current user, so output files are owned by you (not root)
- `-v` — Mounts your project directory so the container can access your data

---

## Verify Installation

After adding the MCP server, you can verify it's working:

```bash
# List registered MCP servers
claude mcp list

# You should see 'forest' in the output
```

In Claude Code, you can now use all 19 FOREST tools:
- `extract_rna_motifs` — Extract terminal RNA motifs from secondary structures
- `design_rna_library` — Design an RNA probe library by combining motifs with DNA barcodes
- `design_dna_templates` — Generate DNA templates with T7 promoter for oligo pool synthesis
- `design_microarray_barcodes` — Design DNA barcode sequences for microarray capture of RNA probes
- `run_forest_workflow` — Run the complete workflow (motifs + library + templates + microarray)
- `submit_motif_extraction` — Submit motif extraction for background processing
- `submit_library_design` — Submit RNA library design for background processing
- `submit_template_design` — Submit DNA template design for background processing
- `submit_microarray_design` — Submit microarray barcode design for background processing
- `submit_comprehensive_workflow` — Submit the complete workflow for background processing
- `submit_batch_motif_extraction` — Submit batch motif extraction for multiple files
- `submit_batch_forest_workflow` — Submit batch workflows for multiple input files
- `validate_input_format` — Validate an input file's format for FOREST tools
- `get_example_data` — Get information about available example datasets
- `get_job_status` — Get the status of a submitted job
- `get_job_result` — Get the results of a completed job
- `get_job_log` — Get log output from a running or completed job
- `cancel_job` — Cancel a running job
- `list_jobs` — List all submitted jobs

---

## Next Steps

- **Detailed documentation**: See [detail.md](detail.md) for comprehensive guides on:
  - Local conda environment setup (alternative to Docker)
  - Standalone scripts (motif extraction, library, template, and microarray design, full workflow)
  - Full tool reference (sync, submit, batch, job management, utility tools)
  - Worked examples, demo data, and configuration files
  - Gemini CLI setup and development notes

---

## Usage Examples

Once registered, you can use the FOREST tools directly in Claude Code. Here are some common workflows:

### Example 1: Terminal Motif Extraction

```
I have RNA secondary structures in dot-bracket format in /path/to/structures.fa. Can you use extract_rna_motifs to extract the terminal motifs and save the results to /path/to/results/motifs.txt?
```

### Example 2: Background Motif Extraction

```
/path/to/large_structures.fa contains many RNA structures. Can you submit it with submit_motif_extraction, check progress with get_job_status, and show me the extracted motifs with get_job_result when the job finishes?
```

### Example 3: Monitor and Manage Jobs

```
Can you list_jobs to show all my FOREST jobs, use get_job_log to show the log of the most recent motif extraction, and cancel_job any job that is still running?
```

---

## Troubleshooting

**Docker not found?**
```bash
docker --version  # Install Docker if missing
```

**Claude Code not found?**
```bash
# Install Claude Code
npm install -g @anthropic-ai/claude-code
```

**`extract_rna_motifs` hangs on large inputs?**
- Motif extraction is slow on large files: a 100-structure file does not finish within 90 s, and the sync tool blocks the server meanwhile
- Use `submit_motif_extraction` for anything beyond a handful of structures

**Output files missing after the run?**
- Only the mounted project directory persists; use absolute input and output paths under the directory you ran `claude mcp add` from

---

## License

Based on [FOREST2020](https://github.com/vineetbansal/forest). See the upstream repository for license terms: https://github.com/vineetbansal/forest
