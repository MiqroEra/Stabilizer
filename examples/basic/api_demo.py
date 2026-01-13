"""
API Usage Examples

Demonstrates different ways to use the stabilizer solver.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from stabilizer import hf

print("="*70)
print("Stabilizer API Usage Examples")
print("="*70)

# Example 1: Basic usage from file
print("\n📚 Example 1: Load from file and run")
print("-"*70)

test_data = """
-2.0 * IIII
0.8 * ZIII
-0.5 * IZII
0.3 * IIZI
"""

with open("test_hamiltonian.txt", "w") as f:
    f.write(test_data.strip())

solver1 = hf("test_hamiltonian.txt")
print(f"Initial energy: {solver1.data[0]:.6f}")
print(f"System size: {solver1.treedepth} qubits")
print(f"Number of terms: {len(solver1.operator)}")

try:
    solver1.run()
except ValueError:
    pass

print(f"Final energy: {solver1.data[0]:.6f}")

# Example 2: Check specific state energy
print("\n📚 Example 2: Calculate energy of specific state")
print("-"*70)

solver2 = hf("test_hamiltonian.txt")
state_string = "0011"  # |0011⟩ state
print(f"Calculating energy for state |{state_string}⟩")

try:
    energy = solver2.get_state_energy(state_string)
    print(f"✅ State energy: {energy:.6f}")
except ValueError as e:
    print(f"⚠️  Error: {e}")

# Example 3: Access solver properties
print("\n📚 Example 3: Access solver properties")
print("-"*70)

solver3 = hf("test_hamiltonian.txt")
print(f"Operators: {solver3.operator[:3]}...")
print(f"Coefficients: {[f'{c:.4f}' for c in solver3.data[:3]]}...")
print(f"States: {solver3.states}")

# Example 4: Print remaining terms
print("\n📚 Example 4: Print remaining terms")
print("-"*70)

solver4 = hf("test_hamiltonian.txt")
try:
    solver4.run()
except:
    pass

print("Using print_remaining_terms():")
solver4.print_remaining_terms()

# Cleanup
os.remove("test_hamiltonian.txt")

print("\n" + "="*70)
print("All examples completed!")
print("="*70)
