#!/usr/bin/env python3
"""Automated integration test runner for FOREST2020 MCP server."""

import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
import asyncio

class FOREST2020TestRunner:
    def __init__(self, server_path: str):
        self.server_path = Path(server_path)
        self.project_root = self.server_path.parent.parent
        self.examples_dir = self.project_root / "examples" / "data"
        self.results = {
            "test_date": datetime.now().isoformat(),
            "server_path": str(server_path),
            "project_root": str(self.project_root),
            "tests": {},
            "issues": [],
            "summary": {}
        }

        # Add project paths to Python path
        sys.path.insert(0, str(self.server_path.parent))
        sys.path.insert(0, str(self.project_root / "scripts"))

    def log_test(self, test_name: str, status: str, **kwargs):
        """Log test result"""
        self.results["tests"][test_name] = {
            "status": status,
            "timestamp": datetime.now().isoformat(),
            **kwargs
        }
        print(f"{'✅' if status == 'passed' else '❌' if status == 'failed' else '⏭️'} {test_name}: {status}")

    def log_issue(self, issue_type: str, description: str, severity: str = "medium"):
        """Log an issue found during testing"""
        self.results["issues"].append({
            "type": issue_type,
            "description": description,
            "severity": severity,
            "timestamp": datetime.now().isoformat()
        })

    def test_server_startup(self) -> bool:
        """Test that server starts without errors."""
        try:
            result = subprocess.run(
                [sys.executable, "-c", "from src.server import mcp; print('OK')"],
                capture_output=True, text=True, timeout=30,
                cwd=self.project_root
            )
            success = result.returncode == 0 and "OK" in result.stdout
            self.log_test("server_startup",
                         "passed" if success else "failed",
                         output=result.stdout,
                         error=result.stderr)
            return success
        except Exception as e:
            self.log_test("server_startup", "error", error=str(e))
            return False

    def test_tool_listing(self) -> bool:
        """Test that all expected tools are available."""
        try:
            result = subprocess.run(
                [sys.executable, "-c", """
import asyncio
from src.server import mcp
async def test():
    tools = await mcp.list_tools()
    print(f"TOOLS_COUNT:{len(tools)}")
    for tool in tools:
        print(f"TOOL:{tool.name}")
asyncio.run(test())
                """],
                capture_output=True, text=True, timeout=30,
                cwd=self.project_root
            )

            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                tool_count = None
                tools = []

                for line in lines:
                    if line.startswith("TOOLS_COUNT:"):
                        tool_count = int(line.split(":")[1])
                    elif line.startswith("TOOL:"):
                        tools.append(line.split(":", 1)[1])

                expected_tools = [
                    "get_job_status", "get_job_result", "get_job_log", "cancel_job", "list_jobs",
                    "extract_rna_motifs", "design_rna_library", "design_dna_templates",
                    "design_microarray_barcodes", "run_forest_workflow",
                    "submit_motif_extraction", "submit_library_design", "submit_template_design",
                    "submit_microarray_design", "submit_comprehensive_workflow",
                    "submit_batch_motif_extraction", "submit_batch_forest_workflow",
                    "validate_input_format", "get_example_data"
                ]

                missing_tools = set(expected_tools) - set(tools)
                unexpected_tools = set(tools) - set(expected_tools)

                if missing_tools or unexpected_tools:
                    self.log_test("tool_listing", "failed",
                                 found_tools=tools,
                                 missing_tools=list(missing_tools),
                                 unexpected_tools=list(unexpected_tools))
                    return False
                else:
                    self.log_test("tool_listing", "passed",
                                 tool_count=tool_count,
                                 tools=tools)
                    return True
            else:
                self.log_test("tool_listing", "failed",
                             output=result.stdout, error=result.stderr)
                return False

        except Exception as e:
            self.log_test("tool_listing", "error", error=str(e))
            return False

    def test_example_data_availability(self) -> bool:
        """Test that example data files exist and are accessible."""
        try:
            required_files = [
                "test.fa.txt",
                "test_100.fa.txt",
                "barcode25mer_100000.txt"
            ]

            missing_files = []
            available_files = []

            for filename in required_files:
                file_path = self.examples_dir / filename
                if file_path.exists():
                    available_files.append({
                        "name": filename,
                        "path": str(file_path),
                        "size": file_path.stat().st_size
                    })
                else:
                    missing_files.append(filename)

            if missing_files:
                self.log_test("example_data_availability", "failed",
                             missing_files=missing_files,
                             available_files=available_files)
                return False
            else:
                self.log_test("example_data_availability", "passed",
                             available_files=available_files)
                return True

        except Exception as e:
            self.log_test("example_data_availability", "error", error=str(e))
            return False

    def test_sync_tool_direct(self, tool_name: str, params: dict) -> bool:
        """Test a synchronous tool by calling it directly."""
        try:
            # Import server and call tool function directly
            test_code = f"""
import sys
sys.path.insert(0, "{self.server_path.parent}")
sys.path.insert(0, "{self.project_root / 'scripts'}")

from server import {tool_name}
import json

try:
    result = {tool_name}(**{params})
    print("RESULT:" + json.dumps(result))
except Exception as e:
    print("ERROR:" + str(e))
            """

            result = subprocess.run(
                [sys.executable, "-c", test_code],
                capture_output=True, text=True, timeout=120,
                cwd=self.project_root
            )

            if result.returncode == 0:
                output_lines = result.stdout.strip().split('\n')
                for line in output_lines:
                    if line.startswith("RESULT:"):
                        result_data = json.loads(line[7:])
                        if result_data.get("status") == "success":
                            self.log_test(f"sync_tool_{tool_name}", "passed",
                                        result=result_data, params=params)
                            return True
                        else:
                            self.log_test(f"sync_tool_{tool_name}", "failed",
                                        result=result_data, params=params)
                            return False
                    elif line.startswith("ERROR:"):
                        self.log_test(f"sync_tool_{tool_name}", "failed",
                                    error=line[6:], params=params)
                        return False

                # If no RESULT or ERROR found
                self.log_test(f"sync_tool_{tool_name}", "failed",
                            output=result.stdout, error=result.stderr, params=params)
                return False
            else:
                self.log_test(f"sync_tool_{tool_name}", "failed",
                            output=result.stdout, error=result.stderr, params=params)
                return False

        except Exception as e:
            self.log_test(f"sync_tool_{tool_name}", "error", error=str(e), params=params)
            return False

    def test_error_handling(self, tool_name: str, invalid_params: dict) -> bool:
        """Test that tools handle errors gracefully."""
        try:
            test_code = f"""
import sys
sys.path.insert(0, "{self.server_path.parent}")
sys.path.insert(0, "{self.project_root / 'scripts'}")

from server import {tool_name}
import json

try:
    result = {tool_name}(**{invalid_params})
    print("RESULT:" + json.dumps(result))
except Exception as e:
    print("ERROR:" + str(e))
            """

            result = subprocess.run(
                [sys.executable, "-c", test_code],
                capture_output=True, text=True, timeout=60,
                cwd=self.project_root
            )

            # For error handling test, we expect either:
            # 1. A result with status="error"
            # 2. A handled exception
            error_handled = False

            if result.returncode == 0:
                output_lines = result.stdout.strip().split('\n')
                for line in output_lines:
                    if line.startswith("RESULT:"):
                        result_data = json.loads(line[7:])
                        if result_data.get("status") == "error":
                            error_handled = True
                            break
                    elif line.startswith("ERROR:"):
                        error_handled = True
                        break

            if error_handled:
                self.log_test(f"error_handling_{tool_name}", "passed",
                            params=invalid_params)
                return True
            else:
                self.log_test(f"error_handling_{tool_name}", "failed",
                            output=result.stdout, error=result.stderr,
                            params=invalid_params,
                            note="Tool did not handle error gracefully")
                return False

        except Exception as e:
            self.log_test(f"error_handling_{tool_name}", "error", error=str(e))
            return False

    def run_all_tests(self):
        """Run comprehensive test suite."""
        print("🧪 Running FOREST2020 MCP Server Integration Tests")
        print("=" * 60)

        # Test 1: Server startup
        print("\n📋 Testing server startup...")
        self.test_server_startup()

        # Test 2: Tool listing
        print("\n📋 Testing tool availability...")
        self.test_tool_listing()

        # Test 3: Example data
        print("\n📋 Testing example data availability...")
        self.test_example_data_availability()

        # Test 4: Sync tools
        print("\n📋 Testing sync tools...")

        # Test get_example_data (utility tool)
        self.test_sync_tool_direct("get_example_data", {})

        # Test validate_input_format
        test_file = str(self.examples_dir / "test.fa.txt")
        self.test_sync_tool_direct("validate_input_format", {
            "input_file": test_file,
            "format_type": "fasta_structure"
        })

        # Test extract_rna_motifs
        self.test_sync_tool_direct("extract_rna_motifs", {
            "input_file": test_file,
            "max_length": 134
        })

        # Test design_rna_library
        barcodes_file = str(self.examples_dir / "barcode25mer_100000.txt")
        self.test_sync_tool_direct("design_rna_library", {
            "input_file": test_file,
            "barcodes_file": barcodes_file,
            "num_barcodes": 2
        })

        # Test 5: Error handling
        print("\n📋 Testing error handling...")

        # Test with invalid file
        self.test_error_handling("extract_rna_motifs", {
            "input_file": "/nonexistent/file.fa"
        })

        # Test with invalid parameters
        self.test_error_handling("design_rna_library", {
            "input_file": test_file,
            "barcodes_file": "/nonexistent/barcodes.txt"
        })

        # Generate summary
        self.generate_summary()

        return self.results

    def generate_summary(self):
        """Generate test summary."""
        total = len(self.results["tests"])
        passed = sum(1 for t in self.results["tests"].values() if t.get("status") == "passed")
        failed = sum(1 for t in self.results["tests"].values() if t.get("status") == "failed")
        errors = sum(1 for t in self.results["tests"].values() if t.get("status") == "error")

        self.results["summary"] = {
            "total_tests": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_rate": f"{passed/total*100:.1f}%" if total > 0 else "0%",
            "ready_for_production": passed == total and len(self.results["issues"]) == 0
        }

        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {total}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"💥 Errors: {errors}")
        print(f"📈 Pass Rate: {self.results['summary']['pass_rate']}")
        print(f"🚀 Production Ready: {'Yes' if self.results['summary']['ready_for_production'] else 'No'}")

        if self.results["issues"]:
            print(f"\n⚠️  Issues Found: {len(self.results['issues'])}")
            for i, issue in enumerate(self.results["issues"], 1):
                print(f"  {i}. {issue['type']}: {issue['description']} [{issue['severity']}]")

def main():
    """Run integration tests."""
    if len(sys.argv) > 1:
        server_path = sys.argv[1]
    else:
        server_path = "src/server.py"

    runner = FOREST2020TestRunner(server_path)
    results = runner.run_all_tests()

    # Save results. Write to an ignored path: reports/step7_integration.json is a
    # frozen snapshot and must not be rewritten (and dirty the tree) on every run.
    results_file = Path("test_results/step7_integration.json")
    results_file.parent.mkdir(exist_ok=True)
    with open(results_file, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n📁 Full results saved to: {results_file}")

    # Exit with appropriate code
    if results["summary"]["ready_for_production"]:
        print("\n🎉 All tests passed! MCP server is ready for production.")
        sys.exit(0)
    else:
        print("\n⚠️  Some tests failed. Please review the results.")
        sys.exit(1)

if __name__ == "__main__":
    main()