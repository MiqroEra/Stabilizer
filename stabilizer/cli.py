#!/usr/bin/env python3
"""
Stabilizer Command-Line Interface

Provides command-line tools for running HF stabilizer calculations.
"""

import argparse
import sys
import json
import time
from pathlib import Path

def create_parser():
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog='stabilizer',
        description='Hartree-Fock Stabilizer Finder using Quaternary Tree Algorithm',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run calculation from Pauli Hamiltonian file
  stabilizer run hamiltonian.txt
  
  # Run with custom tolerance
  stabilizer run hamiltonian.txt --tolerance 1e-8
  
  # Analyze results with detailed output
  stabilizer analyze hamiltonian.txt --verbose
  
  # Save results to JSON
  stabilizer run hamiltonian.txt --output results.json
  
  # Silent mode for scripting
  stabilizer run hamiltonian.txt --quiet

For more information, see: https://github.com/MiqroEra/Stabilizer
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Run command
    run_parser = subparsers.add_parser(
        'run',
        help='Run HF stabilizer calculation'
    )
    run_parser.add_argument(
        'input_file',
        type=str,
        help='Path to Pauli Hamiltonian file'
    )
    run_parser.add_argument(
        '--tolerance', '-t',
        type=float,
        default=1e-6,
        help='Convergence tolerance (default: 1e-6)'
    )
    run_parser.add_argument(
        '--max-iterations', '-m',
        type=int,
        default=1000,
        help='Maximum number of iterations (default: 1000)'
    )
    run_parser.add_argument(
        '--output', '-o',
        type=str,
        default=None,
        help='Output file for results (JSON format)'
    )
    run_parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress output messages'
    )
    run_parser.add_argument(
        '--timing',
        action='store_true',
        help='Show detailed timing information'
    )
    
    # Analyze command
    analyze_parser = subparsers.add_parser(
        'analyze',
        help='Analyze existing calculation results'
    )
    analyze_parser.add_argument(
        'input_file',
        type=str,
        help='Path to Pauli Hamiltonian file'
    )
    analyze_parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Show detailed analysis'
    )
    analyze_parser.add_argument(
        '--show-terms',
        action='store_true',
        help='Display all Pauli terms'
    )
    
    # Version command
    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 0.2.0'
    )
    
    return parser


def command_run(args):
    """Execute the run command."""
    from stabilizer import hf
    
    # Check if input file exists
    if not Path(args.input_file).exists():
        print(f"Error: File '{args.input_file}' not found", file=sys.stderr)
        return 1
    
    try:
        # Initialize solver
        solver = hf(args.input_file)
        
        # Run calculation with timing
        if args.timing:
            start_time = time.time()
        
        # Note: Current version doesn't support max_iterations/tolerance parameters
        # These are handled internally by the Rust solver
        solver.run()
        
        if args.timing:
            elapsed = time.time() - start_time
        
        # Get results
        energy = solver.get_ground_state_energy()
        states = solver.get_states()
        
        # Print results
        if not args.quiet:
            print("\n" + "="*60)
            print("CALCULATION COMPLETED")
            print("="*60)
            print(f"Ground state energy: {energy:.10f} Ha")
            print(f"Stabilizer states: {states}")
            if args.timing:
                print(f"Calculation time: {elapsed*1000:.2f} ms")
            print("="*60)
        
        # Save to file if requested
        if args.output:
            results = {
                'input_file': args.input_file,
                'energy': energy,
                'states': states,
                'num_qubits': solver.num_qubits,
                'num_terms': solver.num_terms,
                'tolerance': args.tolerance,
                'max_iterations': args.max_iterations
            }
            if args.timing:
                results['time_ms'] = elapsed * 1000
            
            with open(args.output, 'w') as f:
                json.dump(results, f, indent=2)
            
            if not args.quiet:
                print(f"\nResults saved to: {args.output}")
        
        return 0
        
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Input error: {e}", file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(f"Runtime error: {e}", file=sys.stderr)
        if "entangled" in str(e).lower():
            print("\nNote: This system appears to have entangled states.", file=sys.stderr)
            print("HF method cannot handle multi-reference character.", file=sys.stderr)
            print("Consider using CASSCF or DMRG methods instead.", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


def command_analyze(args):
    """Execute the analyze command."""
    from stabilizer import hf
    
    # Check if input file exists
    if not Path(args.input_file).exists():
        print(f"Error: File '{args.input_file}' not found", file=sys.stderr)
        return 1
    
    try:
        # Initialize and run
        solver = hf(args.input_file)
        solver.run()
        
        # Get results
        energy = solver.get_ground_state_energy()
        states = solver.get_states()
        
        # Basic analysis
        print("\n" + "="*60)
        print("ANALYSIS RESULTS")
        print("="*60)
        print(f"System information:")
        print(f"  Qubits: {solver.num_qubits}")
        print(f"  Pauli terms: {solver.num_terms}")
        print(f"\nGround state:")
        print(f"  Energy: {energy:.10f} Ha")
        print(f"  States: {states}")
        
        # Show individual qubit states
        if args.verbose:
            print(f"\nQubit states:")
            for i, state in enumerate(states):
                print(f"  Qubit {i}: {state}")
        
        # Show Pauli terms
        if args.show_terms:
            print(f"\nPauli operator decomposition:")
            solver.print_remaining_terms()
        
        print("="*60)
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def main():
    """Main entry point for CLI."""
    parser = create_parser()
    args = parser.parse_args()
    
    # If no command specified, show help
    if args.command is None:
        parser.print_help()
        return 0
    
    # Execute appropriate command
    if args.command == 'run':
        return command_run(args)
    elif args.command == 'analyze':
        return command_analyze(args)
    else:
        parser.print_help()
        return 1


if __name__ == '__main__':
    sys.exit(main())
