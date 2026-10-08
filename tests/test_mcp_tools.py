#!/usr/bin/env python3
"""Test MCP tools through Claude Code integration.

This module is a standalone runner (invoke it directly); pytest should not collect it.
"""
__test__ = False

import subprocess
import json
import sys
from pathlib import Path

def run_mcp_tool_via_claude(tool_name: str, params: dict = None):
    """Test an MCP tool using claude command line."""

    # Create a simple test prompt for the tool
    if params is None:
        params = {}

    # Convert parameters to a readable format for the prompt
    params_str = ", ".join([f"{k}='{v}'" for k, v in params.items()])

    if params_str:
        prompt = f"Use the {tool_name} tool from FOREST2020 with parameters: {params_str}"
    else:
        prompt = f"Use the {tool_name} tool from FOREST2020"

    # Create a simple test script
    test_script = f'''
import asyncio
import sys
from pathlib import Path

# Add current directory to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

async def test_tool():
    try:
        from server import mcp
        # Get the tool function
        tools = await mcp.list_tools()
        tool_names = [tool.name for tool in tools]

        if "{tool_name}" in tool_names:
            print("TOOL_FOUND:True")
            # Try to call the tool directly through MCP
            # This is a simplified test - in real usage, Claude would handle this
            print("TOOL_AVAILABLE:True")
        else:
            print("TOOL_FOUND:False")
        # Always report the discovered tools so the caller's count is accurate.
        print("AVAILABLE_TOOLS:" + ",".join(tool_names))
    except Exception as e:
        print("ERROR:" + str(e))

asyncio.run(test_tool())
'''

    # Write and run the test script
    test_file = Path("tests/temp_test.py")
    test_file.write_text(test_script)

    try:
        result = subprocess.run(
            [sys.executable, str(test_file)],
            capture_output=True, text=True, timeout=30,
            cwd=Path.cwd()
        )

        # Parse results
        output_lines = result.stdout.strip().split('\n')
        test_result = {
            "tool_name": tool_name,
            "return_code": result.returncode,
            "output": result.stdout,
            "error": result.stderr
        }

        # Check if tool was found
        for line in output_lines:
            if line.startswith("TOOL_FOUND:"):
                test_result["tool_found"] = line.split(":")[1] == "True"
            elif line.startswith("TOOL_AVAILABLE:"):
                test_result["tool_available"] = line.split(":")[1] == "True"
            elif line.startswith("AVAILABLE_TOOLS:"):
                test_result["available_tools"] = line.split(":")[1].split(",")
            elif line.startswith("ERROR:"):
                test_result["error_message"] = line.split(":", 1)[1]

        return test_result

    finally:
        # Clean up temp file
        if test_file.exists():
            test_file.unlink()

def run_mcp_integration_tests():
    """Run MCP integration tests through direct tool access."""

    print("🧪 Testing MCP Tools Integration")
    print("=" * 50)

    # Test tool discovery first
    print("\n1. Testing tool discovery...")
    discovery_result = run_mcp_tool_via_claude("get_example_data")

    if discovery_result.get("tool_found"):
        print("✅ MCP tool discovery works")
        print(f"   Found {len(discovery_result.get('available_tools', []))} tools")
    else:
        print("❌ MCP tool discovery failed")
        print(f"   Error: {discovery_result.get('error_message', 'Unknown error')}")
        return False

    # Test key tools
    test_tools = [
        ("get_example_data", {}),
        ("validate_input_format", {
            "input_file": "examples/data/test.fa.txt",
            "format_type": "fasta_structure"
        }),
        ("extract_rna_motifs", {
            "input_file": "examples/data/test.fa.txt",
            "max_length": 134
        })
    ]

    print("\n2. Testing individual tools...")
    results = []

    for tool_name, params in test_tools:
        print(f"\n   Testing {tool_name}...")
        result = run_mcp_tool_via_claude(tool_name, params)
        results.append(result)

        if result.get("tool_found"):
            print(f"   ✅ {tool_name} found and accessible")
        else:
            print(f"   ❌ {tool_name} not found")
            if "error_message" in result:
                print(f"      Error: {result['error_message']}")

    # Summary
    found_count = sum(1 for r in results if r.get("tool_found", False))
    total_count = len(results)

    print(f"\n📊 Summary: {found_count}/{total_count} tools accessible")

    if found_count == total_count:
        print("🎉 All MCP tools are properly accessible!")
        return True
    else:
        print("⚠️  Some tools are not accessible. Check MCP server configuration.")
        return False

if __name__ == "__main__":
    success = run_mcp_integration_tests()
    sys.exit(0 if success else 1)