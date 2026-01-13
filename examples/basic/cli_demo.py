"""
Command-Line Interface Demo

Shows how to use the Stabilizer CLI tools for running calculations
and analyzing results from the command line.
"""

import subprocess
import sys
import os

def run_command(cmd, description):
    """Run a command and display output."""
    print("\n" + "="*70)
    print(description)
    print("="*70)
    print(f"Command: {' '.join(cmd)}\n")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    
    return result.returncode

def main():
    print("="*70)
    print("COMMAND-LINE INTERFACE DEMONSTRATION")
    print("="*70)
    
    # Get path to example file
    script_dir = os.path.dirname(os.path.abspath(__file__))
    example_file = os.path.join(os.path.dirname(script_dir), "datasets/BeH2ene/sourcedata/BeH2-1.32.txt")
    
    if not os.path.exists(example_file):
        print(f"Error: Example file not found: {example_file}")
        return 1
    
    # === Demo 1: Basic run command ===
    run_command(
        [sys.executable, "-m", "stabilizer.cli", "run", example_file],
        "Demo 1: Basic Calculation"
    )
    
    # === Demo 2: Run with custom tolerance ===
    run_command(
        [sys.executable, "-m", "stabilizer.cli", "run", example_file, 
         "--tolerance", "1e-8", "--quiet"],
        "Demo 2: Quiet Mode with Tight Tolerance"
    )
    
    # === Demo 3: Run with timing ===
    run_command(
        [sys.executable, "-m", "stabilizer.cli", "run", example_file, 
         "--timing"],
        "Demo 3: With Timing Information"
    )
    
    # === Demo 4: Analyze command ===
    run_command(
        [sys.executable, "-m", "stabilizer.cli", "analyze", example_file],
        "Demo 4: Analysis Mode"
    )
    
    # === Demo 5: Verbose analysis ===
    run_command(
        [sys.executable, "-m", "stabilizer.cli", "analyze", example_file, 
         "--verbose"],
        "Demo 5: Verbose Analysis"
    )
    
    # === Demo 6: Show Pauli terms ===
    run_command(
        [sys.executable, "-m", "stabilizer.cli", "analyze", example_file, 
         "--show-terms"],
        "Demo 6: Display Pauli Terms"
    )
    
    # === Demo 7: Save to JSON ===
    output_file = "results.json"
    run_command(
        [sys.executable, "-m", "stabilizer.cli", "run", example_file, 
         "--output", output_file, "--quiet"],
        "Demo 7: Save Results to JSON"
    )
    
    # Show the JSON output if it was created
    if os.path.exists(output_file):
        print("\nGenerated JSON output:")
        with open(output_file, 'r') as f:
            print(f.read())
        os.remove(output_file)  # Clean up
    
    print("\n" + "="*70)
    print("CLI DEMONSTRATIONS COMPLETE")
    print("="*70)
    print("\nYou can use these commands directly from your terminal:")
    print("  python -m stabilizer.cli run <hamiltonian_file>")
    print("  python -m stabilizer.cli analyze <hamiltonian_file>")
    print("\nFor help:")
    print("  python -m stabilizer.cli --help")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
