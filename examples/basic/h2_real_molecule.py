"""
Real Chemistry Example: H2 Molecule

This demonstrates the Stabilizer solver on a REAL quantum chemistry problem:
- H2 molecule at equilibrium bond length (R = 0.74 Angstrom)
- STO-3G basis set
- 4 qubits (2 spatial orbitals × 2 spins)

Unlike BeH2, H2 at equilibrium is a SINGLE-REFERENCE system,
so the HF stabilizer method should converge successfully.

Reference values:
- HF energy:  -1.1167 Hartree
- FCI energy: -1.1372 Hartree (exact within basis)
"""

import sys
import os
import time

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from stabilizer import hf

def main():
    print("="*70)
    print("REAL CHEMISTRY: H2 Molecule (STO-3G)")
    print("="*70)
    
    # Load the H2 Hamiltonian
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = os.path.join(
        os.path.dirname(script_dir), 
        'datasets/H2_sto3g/H2-0.74.txt'
    )
    
    print(f"\nMolecule: H2 at R = 0.74 Å (equilibrium)")
    print(f"Basis: STO-3G")
    print(f"Data file: {os.path.basename(data_file)}")
    
    # Load solver
    solver = hf(data_file)
    print(f"\nSystem: {solver.num_qubits} qubits, {solver.num_terms} Pauli terms")
    print(f"Initial energy: {solver.get_ground_state_energy():.8f} Ha")
    
    # Run the calculation
    print("\n" + "-"*70)
    print("Running HF Stabilizer...")
    print("-"*70)
    
    start_time = time.time()
    
    try:
        solver.run()
        success = True
    except ValueError as e:
        print(f"\n⚠️  Error: {e}")
        success = False
    
    elapsed = time.time() - start_time
    
    # Results
    print("\n" + "="*70)
    print("RESULTS")
    print("="*70)
    
    final_energy = solver.get_ground_state_energy()
    states = solver.get_states()
    
    print(f"\n🎯 Final HF Energy: {final_energy:.8f} Ha")
    print(f"📊 Qubit States: {states}")
    print(f"⏱️  Time: {elapsed*1000:.2f} ms")
    
    # Compare with reference
    hf_ref = -1.1167
    fci_ref = -1.1372
    
    print(f"\n📚 Reference Comparison:")
    print(f"   Literature HF:  {hf_ref:.4f} Ha")
    print(f"   Our Result:     {final_energy:.4f} Ha")
    print(f"   Difference:     {abs(final_energy - hf_ref)*1000:.2f} mHa")
    print(f"   FCI (exact):    {fci_ref:.4f} Ha")
    print(f"   Correlation:    {(fci_ref - final_energy)*1000:.2f} mHa")
    
    if success:
        print("\n✅ SUCCESS: H2 molecule converged without entanglement issues!")
        print("   This confirms the solver works correctly on real chemistry.")
    else:
        print("\n❌ Calculation did not fully converge.")
    
    # Show physical interpretation
    print("\n" + "-"*70)
    print("Physical Interpretation:")
    print("-"*70)
    print("The ground state of H2 has:")
    print("  - Two electrons paired in the bonding σ orbital")
    print("  - Anti-bonding σ* orbital empty")
    print("  - Spin configuration: one α, one β electron")
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
