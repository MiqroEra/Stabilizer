"""
Performance Scaling Test

Tests solver performance with different system sizes.
"""

import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from stabilizer import hf

print("="*70)
print("Performance Scaling Test")
print("="*70)

def generate_test_hamiltonian(n_qubits, n_terms):
    """Generate a random-like Hamiltonian for testing."""
    import random
    random.seed(42)  # For reproducibility
    
    lines = []
    # Identity term
    lines.append(f"{-10.0:.6f} * {'I' * n_qubits}")
    
    # Add some Z terms
    for i in range(min(n_terms - 1, n_qubits)):
        coeff = random.uniform(-1, 1)
        op = 'I' * i + 'Z' + 'I' * (n_qubits - i - 1)
        lines.append(f"{coeff:.6f} * {op}")
    
    return '\n'.join(lines)

# Test different sizes
test_cases = [
    (10, 11, "Small (10 qubits)"),
    (50, 51, "Medium (50 qubits)"),
    (100, 101, "Large (100 qubits)"),
    (200, 201, "Very Large (200 qubits)"),
]

print("\nTesting solver performance on different system sizes:")
print("-"*70)
print(f"{'Size':<20} {'Qubits':>8} {'Terms':>8} {'Time (ms)':>12} {'Terms/ms':>12}")
print("-"*70)

results = []

for n_qubits, n_terms, description in test_cases:
    # Generate test case
    hamiltonian = generate_test_hamiltonian(n_qubits, n_terms)
    filename = f"test_{n_qubits}q.txt"
    
    with open(filename, 'w') as f:
        f.write(hamiltonian)
    
    try:
        # Time the solver
        start_time = time.perf_counter()
        solver = hf(filename)
        
        try:
            solver.run()
        except ValueError:
            pass  # Expected for some cases
        
        elapsed = (time.perf_counter() - start_time) * 1000  # Convert to ms
        
        throughput = n_terms / elapsed if elapsed > 0 else 0
        
        print(f"{description:<20} {n_qubits:>8} {n_terms:>8} {elapsed:>12.4f} {throughput:>12.2f}")
        
        results.append((n_qubits, elapsed))
        
    except Exception as e:
        print(f"{description:<20} {n_qubits:>8} {n_terms:>8} {'ERROR':<12} {str(e)[:20]}")
    
    finally:
        # Cleanup
        if os.path.exists(filename):
            os.remove(filename)

# Analysis
if len(results) >= 2:
    print("\n" + "-"*70)
    print("Scaling Analysis:")
    print("-"*70)
    
    for i in range(1, len(results)):
        prev_qubits, prev_time = results[i-1]
        curr_qubits, curr_time = results[i]
        
        size_ratio = curr_qubits / prev_qubits
        time_ratio = curr_time / prev_time if prev_time > 0 else 0
        
        print(f"{prev_qubits} → {curr_qubits} qubits: "
              f"{size_ratio:.2f}x size increase → {time_ratio:.2f}x time increase")

print("\n" + "="*70)
print("Performance scaling test completed!")
print("="*70)
print("\nNote: Actual performance depends on Hamiltonian structure and convergence.")
