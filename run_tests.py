#!/usr/bin/env python
"""
Test runner with comprehensive logging and reporting.

Usage:
    python run_tests.py              # Run all tests
    python run_tests.py --quick      # Skip slow tests
    python run_tests.py --html       # Generate HTML report
    python run_tests.py --coverage   # Run with coverage
"""
import subprocess
import sys
import os
from pathlib import Path

def main():
    """Run tests with specified options."""
    # Ensure we're in the project root
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    # Create logs directory
    logs_dir = project_root / "tests" / "logs"
    logs_dir.mkdir(exist_ok=True)
    
    # Base pytest command
    cmd = [
        sys.executable, "-m", "pytest",
        "tests/",
        "-v",
        "--tb=short",
        "-ra",
    ]
    
    # Parse arguments
    args = sys.argv[1:]
    
    if "--quick" in args:
        cmd.extend(["-m", "not slow"])
        args.remove("--quick")
    
    if "--html" in args:
        cmd.extend(["--html=test_report.html", "--self-contained-html"])
        args.remove("--html")
    
    if "--coverage" in args:
        cmd.extend([
            "--cov=stabilizer",
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov",
        ])
        args.remove("--coverage")
    
    # Add any remaining arguments
    cmd.extend(args)
    
    print(f"Running: {' '.join(cmd)}")
    print("=" * 60)
    
    # Run pytest
    result = subprocess.run(cmd)
    
    # Print summary
    print("=" * 60)
    if result.returncode == 0:
        print("[PASS] All tests passed!")
    else:
        print(f"[FAIL] Tests failed with exit code {result.returncode}")
    
    # Print log location
    log_file = logs_dir / "test_run.log"
    if log_file.exists():
        print(f"\nDetailed log: {log_file}")
    
    # Print HTML report location
    html_report = project_root / "test_report.html"
    if html_report.exists():
        print(f"HTML report: {html_report}")
    
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
