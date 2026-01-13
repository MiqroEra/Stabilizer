"""
Real Chemistry Benchmark (BeH2)
Uses actual Hamiltonian data from sourcedata/BeH2-1.32.txt
"""
import sys
import os
import time

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from stabilizer import hf

def run_benchmark():
    file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'datasets/BeH2ene/sourcedata/BeH2-1.32.txt')
    print("="*60)
    print(f"Running Real (Chemical) Hamiltonian: BeH2 (R=1.32A)")
    print(f"Data source: {file_path}")
    print("="*60)
    
    start_time = time.time()
    try:
        # Load the solver with the file
        solver = hf(file_path)
        print(f"Loaded Hamiltonian: {solver.num_qubits} qubits, {solver.num_terms} terms")
        
        # Run
        print("Starting solver...")
        solver.run()
        
    except Exception as e:
        print(f"\nCaught expected exception (or error): {e}")
    
    end_time = time.time()
    print("-" * 60)
    print(f"Execution time: {end_time - start_time:.4f} seconds")

if __name__ == "__main__":
    run_benchmark()
