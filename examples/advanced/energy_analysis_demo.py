"""
Energy Analysis Demo

Demonstrates the new energy decomposition analysis features in Stabilizer.
Shows how to analyze Pauli operator contributions and energy breakdown.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from stabilizer import hf

def main():
    print("="*70)
    print("ENERGY DECOMPOSITION ANALYSIS DEMONSTRATION")
    print("="*70)
    
    # Use a simple test file that won't have entangled states
    example_file = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "datasets/test_hamiltonian.txt"
    )
    
    if not os.path.exists(example_file):
        print(f"Error: Example file not found: {example_file}")
        return 1
    
    print(f"\nLoading Hamiltonian from: test_hamiltonian.txt")
    solver = hf(example_file)
    
    print(f"System: {solver.num_qubits} qubits, {solver.num_terms} Pauli terms")
    
    # Run the calculation
    print("\nRunning HF stabilizer calculation...")
    solver.run()
    
    # Get basic results
    energy = solver.get_ground_state_energy()
    states = solver.get_states()
    
    print(f"\nGround state energy: {energy:.10f} Ha")
    print(f"Final states: {states}")
    
    # === NEW FEATURE 1: Analyze by Pauli Type ===
    print("\n" + "-"*70)
    print("1. ANALYSIS BY PAULI OPERATOR TYPE")
    print("-"*70)
    
    pauli_contrib = solver.analyze_pauli_contributions()
    print("\nEnergy contributions grouped by Pauli operator type:")
    print(f"{'Operator Type':<15} {'Energy (Ha)':<15} {'Percentage'}")
    print("-"*50)
    
    total = sum(abs(e) for e in pauli_contrib.values())
    for pauli_type, energy in sorted(pauli_contrib.items(), 
                                     key=lambda x: abs(x[1]), 
                                     reverse=True):
        percentage = abs(energy) / total * 100 if total > 0 else 0
        print(f"{pauli_type:<15} {energy:>12.6f}   {percentage:>6.2f}%")
    
    # === NEW FEATURE 2: Analyze by Operator Order ===
    print("\n" + "-"*70)
    print("2. ANALYSIS BY NUMBER OF NON-IDENTITY OPERATORS")
    print("-"*70)
    
    order_analysis = solver.analyze_energy_by_order()
    print("\nEnergy breakdown by operator order:")
    print(f"{'Order':<10} {'Energy (Ha)':<15} {'# Terms':<10} {'Avg/Term'}")
    print("-"*55)
    
    for order, energy, count in order_analysis['orders']:
        avg_per_term = energy / count if count > 0 else 0
        print(f"{order:<10} {energy:>12.6f}   {count:<10} {avg_per_term:>10.6f}")
    
    print(f"\nTotal energy: {order_analysis['total']:.10f} Ha")
    
    # === NEW FEATURE 3: Dominant Terms ===
    print("\n" + "-"*70)
    print("3. DOMINANT PAULI TERMS")
    print("-"*70)
    
    dominant = solver.get_dominant_terms(15)
    print("\nTop 15 contributing Pauli terms:")
    print(f"{'Rank':<6} {'Pauli String':<25} {'Coefficient (Ha)'}")
    print("-"*60)
    
    for i, (pauli_str, coeff) in enumerate(dominant, 1):
        # Truncate long Pauli strings for display
        display_str = pauli_str if len(pauli_str) <= 25 else pauli_str[:22] + "..."
        print(f"{i:<6} {display_str:<25} {coeff:>15.8f}")
    
    # === NEW FEATURE 4: Comprehensive Analysis ===
    print("\n" + "-"*70)
    print("4. COMPREHENSIVE ENERGY ANALYSIS")
    print("-"*70)
    
    # This combines all analysis methods with nice formatting
    analysis = solver.analyze_energy(verbose=True)
    
    # Can also access the raw data
    print("\n" + "="*70)
    print("ANALYSIS COMPLETE")
    print("="*70)
    print("\nThe analysis dictionary contains:")
    print(f"  - total_energy: {analysis['total_energy']}")
    print(f"  - num_qubits: {analysis['num_qubits']}")
    print(f"  - num_terms: {analysis['num_terms']}")
    print(f"  - pauli_types: {len(analysis['pauli_types'])} types")
    print(f"  - by_order: {len(analysis['by_order']['orders'])} orders")
    print(f"  - dominant_terms: {len(analysis['dominant_terms'])} terms")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
