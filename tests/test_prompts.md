# Test Prompts for FOREST2020 MCP Server

## Tool Discovery Tests

### Prompt 1: List All Tools
"What MCP tools are available from FOREST2020? Give me a brief description of each."

### Prompt 2: Tool Details
"Explain how to use the extract_rna_motifs tool, including all parameters."

## Sync Tool Tests

### Prompt 3: Basic Execution - extract_rna_motifs
"Use extract_rna_motifs with input_file='examples/data/test.fa.txt'"

### Prompt 4: Basic Execution - design_rna_library
"Run design_rna_library on examples/data/test.fa.txt with barcodes_file='examples/data/barcode25mer_100000.txt'"

### Prompt 5: Basic Execution - design_dna_templates
"Use design_dna_templates with input_file='examples/data/test.fa.txt' and barcodes_file='examples/data/barcode25mer_100000.txt'"

### Prompt 6: Basic Execution - design_microarray_barcodes
"Run design_microarray_barcodes on examples/data/test.fa.txt with barcodes_file='examples/data/barcode25mer_100000.txt'"

### Prompt 7: Complete Workflow
"Run run_forest_workflow with input_file='examples/data/test.fa.txt', barcodes_file='examples/data/barcode25mer_100000.txt', output_dir='results/workflow_test/'"

### Prompt 8: Validate Input Format
"Use validate_input_format on examples/data/test.fa.txt with format_type='fasta_structure'"

### Prompt 9: Get Example Data
"Use get_example_data to show me what test files are available"

### Prompt 10: Error Handling
"Try running extract_rna_motifs with a non-existent file '/fake/path.fa'"

### Prompt 11: Custom Parameters - extract_rna_motifs
"Run extract_rna_motifs on examples/data/test.fa.txt with max_length=50 and save output to results/motifs_test.txt"

### Prompt 12: Custom Parameters - design_rna_library
"Use design_rna_library with examples/data/test.fa.txt, barcodes_file='examples/data/barcode25mer_100000.txt', num_barcodes=3, and save output to results/library_test.txt"

## Submit API Tests

### Prompt 13: Submit Long Task
"Submit a submit_motif_extraction job for examples/data/test_100.fa.txt"

### Prompt 14: Check Job Status
"What's the status of job <job_id>?"

### Prompt 15: Get Results
"Show me the results of job <job_id>"

### Prompt 16: View Logs
"Show the last 30 lines of logs for job <job_id>"

### Prompt 17: List Jobs
"List all jobs with status 'completed'"

### Prompt 18: Submit Library Design
"Submit submit_library_design job with input_file='examples/data/test_100.fa.txt', barcodes_file='examples/data/barcode25mer_100000.txt', num_barcodes=5"

### Prompt 19: Submit Template Design
"Submit submit_template_design job for examples/data/test_100.fa.txt with barcodes_file='examples/data/barcode25mer_100000.txt'"

### Prompt 20: Submit Microarray Design
"Submit submit_microarray_design job for examples/data/test_100.fa.txt with barcodes_file='examples/data/barcode25mer_100000.txt'"

### Prompt 21: Submit Comprehensive Workflow
"Submit submit_comprehensive_workflow job with input_file='examples/data/test_100.fa.txt', barcodes_file='examples/data/barcode25mer_100000.txt', output_dir='results/comprehensive_test/'"

## Batch Processing Tests

### Prompt 22: Batch Motif Extraction
"Use submit_batch_motif_extraction to process multiple files: ['examples/data/test.fa.txt', 'examples/data/test_100.fa.txt'] with output_dir='results/batch_motifs/'"

### Prompt 23: Batch Forest Workflow
"Use submit_batch_forest_workflow to process ['examples/data/test.fa.txt', 'examples/data/test_100.fa.txt'] with barcodes_file='examples/data/barcode25mer_100000.txt' and output_dir='results/batch_forest/'"

### Prompt 24: Job Management
"List all jobs, then cancel any pending jobs, then show me the job logs for the most recent job"

## End-to-End Scenarios

### Prompt 25: Full Workflow
"Analyze the RNA sequences in examples/data/test.fa.txt:
1. First validate the input format
2. Extract motifs with max_length=100
3. Design an RNA library with 3 barcodes per motif
4. Generate DNA templates
5. Summarize the results"

### Prompt 26: Large Dataset Processing
"Process the large dataset examples/data/test_100.fa.txt:
1. Submit it for motif extraction (async)
2. While it's running, check the status
3. When complete, submit it for comprehensive workflow
4. Show me all job statuses"

### Prompt 27: Conditional Processing
"Check if examples/data/test_100.fa.txt is a valid FASTA file. If valid and has more than 50 sequences, submit it for batch processing. Otherwise, process it directly."

### Prompt 28: Error Recovery
"Submit a motif extraction job with invalid parameters. Show me the error, then submit a correct job and track it to completion."

### Prompt 29: Performance Comparison
"Process the same small dataset (examples/data/test.fa.txt) using both sync and async methods. Compare the results and timing."

### Prompt 30: Complete Pipeline Demo
"Demonstrate the complete FOREST workflow:
1. Show available example data
2. Validate input format
3. Run sync motif extraction on small file
4. Submit async comprehensive workflow on larger file
5. Show job progress
6. Get final results and summarize the analysis"