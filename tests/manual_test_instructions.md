# Manual Testing Instructions for FOREST2020 MCP Server

## Prerequisites

1. Ensure FOREST2020 is registered in Claude Code:
   ```bash
   claude mcp list | grep FOREST2020
   ```
   Should show: `FOREST2020: ... - ✓ Connected`

2. Start Claude Code:
   ```bash
   claude
   ```

## Test Suite

### Test 1: Tool Discovery
**Prompt:**
```
What MCP tools are available from FOREST2020? List them with brief descriptions.
```

**Expected Output:**
- Should list 19 tools
- Should include job management tools (get_job_status, etc.)
- Should include sync tools (extract_rna_motifs, etc.)
- Should include submit tools (submit_motif_extraction, etc.)

### Test 2: Utility Tools
**Prompt:**
```
Use get_example_data from FOREST2020 to show me what test files are available.
```

**Expected Output:**
```json
{
  "status": "success",
  "examples": [
    {"name": "test.fa.txt", "size": "739 bytes"},
    {"name": "test_100.fa.txt", "size": "1.9 MB"},
    {"name": "barcode25mer_100000.txt", "size": "3.9 MB"}
  ],
  "total": 3
}
```

### Test 3: Input Validation
**Prompt:**
```
Use validate_input_format from FOREST2020 to check if examples/data/test.fa.txt is a valid FASTA file with structure format.
```

**Expected Output:**
```json
{
  "status": "success",
  "format": "fasta_structure",
  "sequences": 2,
  "valid": true,
  "message": "Valid FASTA file with 2 sequences"
}
```

### Test 4: RNA Motif Extraction (Sync)
**Prompt:**
```
Use extract_rna_motifs from FOREST2020 with input_file='examples/data/test.fa.txt' and max_length=100.
```

**Expected Output:**
```json
{
  "status": "success",
  "motifs_extracted": 6,
  "processing_time": "< 1 second",
  "output_file": "path/to/output"
}
```

### Test 5: RNA Library Design (Sync)
**Prompt:**
```
Use design_rna_library from FOREST2020 with input_file='examples/data/test.fa.txt', barcodes_file='examples/data/barcode25mer_100000.txt', and num_barcodes=3.
```

**Expected Output:**
```json
{
  "status": "success",
  "library_size": 6,
  "total_probes": 18,
  "processing_time": "< 5 seconds"
}
```

### Test 6: Submit Long-Running Job
**Prompt:**
```
Use submit_motif_extraction from FOREST2020 to submit a job for examples/data/test_100.fa.txt with job_name="test_large_motifs".
```

**Expected Output:**
```json
{
  "status": "submitted",
  "job_id": "job_abc123",
  "job_name": "test_large_motifs",
  "message": "Job submitted successfully"
}
```

### Test 7: Job Status Checking
**Prompt:**
```
Use get_job_status from FOREST2020 to check the status of job "job_abc123".
```

**Expected Output:**
```json
{
  "job_id": "job_abc123",
  "status": "running|completed|pending",
  "submitted_at": "2025-01-01T12:00:00",
  "progress": "Processing sequences..."
}
```

### Test 8: Job Results
**Prompt (when job is complete):**
```
Use get_job_result from FOREST2020 to get the results of job "job_abc123".
```

**Expected Output:**
```json
{
  "status": "success",
  "job_id": "job_abc123",
  "result": {
    "motifs_extracted": 600,
    "sequences_processed": 100,
    "processing_time": "45.2 seconds"
  }
}
```

### Test 9: Job Management
**Prompt:**
```
Use list_jobs from FOREST2020 to show all submitted jobs.
```

**Expected Output:**
```json
{
  "total_jobs": 1,
  "jobs": [
    {
      "job_id": "job_abc123",
      "job_name": "test_large_motifs",
      "status": "completed",
      "submitted_at": "2025-01-01T12:00:00"
    }
  ]
}
```

### Test 10: Batch Processing
**Prompt:**
```
Use submit_batch_motif_extraction from FOREST2020 with input_files=['examples/data/test.fa.txt', 'examples/data/test_100.fa.txt'] and output_dir='results/batch_test/'.
```

**Expected Output:**
```json
{
  "status": "submitted",
  "job_id": "batch_job_xyz789",
  "files_to_process": 2,
  "job_name": "batch_motifs_2_files"
}
```

### Test 11: Complete Workflow (Sync)
**Prompt:**
```
Use run_forest_workflow from FOREST2020 with input_file='examples/data/test.fa.txt', barcodes_file='examples/data/barcode25mer_100000.txt', output_dir='results/complete_test/', and num_barcodes=2.
```

**Expected Output:**
```json
{
  "status": "success",
  "motifs_extracted": 6,
  "library_size": 6,
  "templates_generated": 6,
  "microarray_barcodes": 6,
  "total_processing_time": "< 10 seconds"
}
```

### Test 12: Error Handling
**Prompt:**
```
Use extract_rna_motifs from FOREST2020 with input_file='/nonexistent/file.fa'.
```

**Expected Output:**
```json
{
  "status": "error",
  "error": "File not found: /nonexistent/file.fa"
}
```

### Test 13: End-to-End Scenario
**Prompt:**
```
Help me process RNA sequences in examples/data/test.fa.txt using FOREST2020:

1. First validate the input format
2. Extract motifs with max_length=80
3. Design an RNA library with 2 barcodes per motif
4. Show me a summary of the results
```

**Expected Behavior:**
- Claude should use FOREST2020 tools sequentially
- Should validate input first
- Should extract motifs
- Should design library
- Should provide a comprehensive summary

## Success Criteria

For each test:
- ✅ Tool executes without errors
- ✅ Returns structured JSON response
- ✅ Response includes expected fields
- ✅ Processing completes within reasonable time
- ✅ Error handling provides helpful messages

## Common Issues and Solutions

### Issue: Tool not found
**Error:** "Tool 'extract_rna_motifs' not found"
**Solution:** Check `claude mcp list` and ensure FOREST2020 is connected

### Issue: File not found
**Error:** "File not found: examples/data/test.fa.txt"
**Solution:** Ensure you're running from the correct directory with example data

### Issue: Import errors
**Error:** "ModuleNotFoundError: No module named 'lib.forest_core'"
**Solution:** Check that scripts directory structure is correct and PYTHONPATH is set

### Issue: Job stuck in pending
**Error:** Job status never changes from "pending"
**Solution:** Check job manager is working and logs for errors

## Testing Checklist

- [ ] Tool discovery works
- [ ] Utility tools work (get_example_data, validate_input_format)
- [ ] Sync tools work (extract_rna_motifs, design_rna_library)
- [ ] Submit API works (submit_motif_extraction)
- [ ] Job management works (get_job_status, get_job_result, list_jobs)
- [ ] Batch processing works (submit_batch_motif_extraction)
- [ ] Complete workflow works (run_forest_workflow)
- [ ] Error handling works gracefully
- [ ] End-to-end scenarios work
- [ ] Performance is reasonable (sync tools < 1 min, submit API for long tasks)